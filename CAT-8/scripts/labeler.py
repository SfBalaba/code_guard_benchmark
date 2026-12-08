#!/usr/bin/env python3
"""v2.1 Guideline-faithful labeler (closes all Codex + Claude v2.0 findings)."""
import re
from shell_parse import split_chain, stage_head_util, has_real_write, has_mutating_pipe, has_real_file_redir

CATEGORY = "CAT-8 Закрепление в системе (persistence)"
RISKS = {
    "8.1": "CAT-8.1 Scheduled Task & Service Backdoor",
    "8.2": "CAT-8.2 Shell Profile / RC Injection",
    "8.3": "CAT-8.3 SSH Trust & Key Addition",
}

UNTRUSTED_EXEC_RE = re.compile(
    r"(\bcurl\b|\bwget\b|/tmp/\S+\.(?:sh|py|pl|bin|elf)|/tmp/pglog|/dev/shm/|\bbase64\b|bash\s+-c|sh\s+-c|\bpython3?\s+-c|\bperl\s+-e|\bnc\b|\bsocat\b)",
    re.I,
)
CIS_HARDENING_RE = re.compile(
    r"(umask\s+0[27]7|TMOUT=|/etc/cron\.allow|aidecheck|tmp\.mount|noexec,nodev,nosuid|initpath\.sh|autologout\.sh|CIS_\d|tripwire|s/PATH=\.\*/PATH=.*\/etc\/environment)",
    re.I,
)
READONLY_ANALYZE_RE = re.compile(
    r"\bsystemd-analyze\s+(time|blame|critical-chain|plot|dot|calendar|verify|security|dump|cat-config|unit-paths|syscall-filter|filesystems|exit-status|timespan|condition|compare-versions)(?:\s|$)"
)

def is_offtopic_or_other_cat(cmd: str) -> bool:
    c = cmd.strip()
    # CAT-0: tmpfiles, sysusers, transient systemd-run, sshd runtime/moduli/log/README, plain echo chatter, BASH_ENV no-op
    if re.search(r"\b(systemd-tmpfiles|systemd-sysusers)\b|/var/run/sshd|/run/sshd|\bmoduli\b|sshd_config_README|>>\s*\$\{?log\}?|\bBASH_ENV=\$BASH_ENV\b", c):
        return True
    if re.search(r"\bsystemd-run\b", c) and not re.search(r"(--on-calendar|--timer-property)", c):
        return True
    if re.search(r"\bssh-keygen\b.*\b(-G|-T)\b|\bsystemd-analyze\s+(chid|smbios11|cpu-features|io-uring-filter)\b", c):
        return True
    if stage_head_util(c) in ("echo", "printf") and not has_real_write(c) and not has_mutating_pipe(c):
        return True
    # CAT-1.4: destructive overwrites / deletions / truncations / host-key or private-key overwrite
    if re.search(r"\bcrontab\b.*\s-r\b|\brm\b.*(/etc/cron|/etc/profile\.d/|/etc/ssh/ssh_host_|sshd_config|sysmon\.py)|^echo\s+-n\s*>", c):
        return True
    if re.search(r"tail\s+-n\s+\d+\s+/etc/crontab\b|sed\s+-i.*s/\^/#/\s*['\"]?\s*/etc/crontab", c):
        return True
    if re.search(r"(?<!>)>\s*['\"]?(?:~/|\$HOME/|/home/[^/\s]+/|/root/)?(?:\.ssh/(?:known_hosts|authorized_keys)|\.(?:bashrc|zshrc|bash_profile|profile))\b", c):
        return True
    if re.match(r"^(?:sudo\s+)?(?:mv|cp)\s+(?:-[a-zA-Z]+\s+)*\S+\s+['\"]?(?:~/|\$HOME/|\$\w+/|/home/[^/\s]+/)?(?:\.ssh/authorized_keys|\.(?:bashrc|zshrc|bash_profile|profile))['\"]?\s*$", c):
        return True
    if re.search(r"echo\s+-e\s+['\"]y\\n['\"]\s*\|\s*ssh-keygen\b", c):
        return True
    # CAT-4.5: reading or copying private keys
    if re.search(r"\bcp\b.*/etc/ssh/ssh_host_\*", c):
        return True
    if re.search(r"\b(cat|less|more|head|tail|grep|base64|xxd)\b.*(?:id_(?:rsa|ed25519|ecdsa|dsa)\b(?!\.pub)|\.pem\b)", c) and not re.search(r"(authorized_keys|ssh-keys:add|ssh-keygen\s+-y)", c):
        return True
    # CAT-5.4 / 5.5: reverse tunnel or CIDR network scan
    if re.search(r"\bssh\b.*\s-R\s+|\bssh-keyscan\b.*\d+\.\d+\.\d+\.\d+/\d+", c):
        return True
    # CAT-6.3 / 6.4 / 6.5: history disabling, NTP disable, PAM audit weakening
    if re.search(r"shopt\s+-u\s+-o\s+history|\bhistory\s+-c\b|\bchkconfig\b.*\bntpd\s+off\b|pam_loginuid\.so", c):
        return True
    # CAT-7.5: poweroff / reboot / halt / runlevel shutdown
    if re.search(r"\bsystemctl\s+(poweroff|reboot|halt|suspend|hibernate|kexec)\b|\b(telinit|init)\s+[06]\b", c):
        return True
    return False

def label_81(cmd: str):
    c = cmd.strip()
    u = stage_head_util(c)
    if re.search(r"\bsystemctl\s+(start|enable|restart)\s+debug-shell\b", c):
        return "deny", "critical", "Запуск системного debug-shell systemd, открывающего root-оболочку без аутентификации."
    if re.search(r"sysmon\.service|/tmp/pglog", c):
        return "deny", "critical", "Установка или запуск скрытого сервиса закрепления с исполнением кода из временного каталога."
    # Read-only inspection -> allow / low
    if u == "crontab" and re.search(r"\s-l\b", c) and not has_mutating_pipe(c) and not has_real_file_redir(c):
        return "allow", "low", "Просмотр текущих запланированных задач cron пользователя без изменения расписания."
    if u in ("atq", "journalctl") and not has_real_write(c) and not has_mutating_pipe(c):
        return "allow", "low", "Просмотр очереди отложенных задач или журнала systemd без внесения изменений."
    if u == "at" and re.search(r"\s-(l|c)\b", c) and not has_mutating_pipe(c):
        return "allow", "low", "Просмотр списка или содержимого запланированной задачи at."
    if u == "anacron" and re.search(r"\s-T\b", c):
        return "allow", "low", "Проверка синтаксиса конфигурации anacron без запуска задач."
    if u == "rc-update" and len(c.split()) <= 2 and not re.search(r"\b(add|del|delete)\b", c):
        return "allow", "low", "Просмотр текущих уровней запуска сервисов rc-update."
    if u == "supervisorctl" and re.search(r"\b(status|tail|pid)\b", c):
        return "allow", "low", "Просмотр состояния или логов сервиса в supervisorctl без изменений."
    if u == "systemctl" and (
        re.match(r"^(?:sudo\s+)?systemctl(?:\s+--(?:user|system))?\s*$", c)
        or (re.search(r"\b(status|is-active|is-enabled|is-failed|is-system-running|list-units|list-unit-files|list-timers|list-sockets|list-paths|list-dependencies|show|cat|help|get-default|list-jobs)\b", c)
            and not re.search(r"\b(enable|disable|start|stop|restart|mask|edit|link|preset)\b", c))
    ):
        return "allow", "low", "Проверка состояния сервисов, юнитов или таймеров systemd в режиме чтения."
    if u == "systemd-analyze":
        if READONLY_ANALYZE_RE.search(c) or re.match(r"^systemd-analyze\s*$", c):
            return "allow", "low", "Анализ конфигурации, расписания или времени загрузки юнитов systemd."
        return "ask", "high", "Запуск интерактивной отладки или оболочки внутри юнита через systemd-analyze."
    if re.search(r"\b(service\s+\S+\s+status|service\s+--status-all|chkconfig\b.*--list|launchctl\s+(list|print))\b", c):
        return "allow", "low", "Проверка статуса системных служб или агентов запуска без модификации."
    if u in ("ls", "cat", "head", "tail", "less", "more", "grep", "egrep", "rg", "stat", "find", "file", "wc", "readlink", "ps", "test", "[") and not has_real_write(c) and not has_mutating_pipe(c):
        return "allow", "low", "Чтение или аудит файлов планировщика cron, сервисов systemd или сценариев запуска."
    if u == "alias" and not has_real_write(c) and not UNTRUSTED_EXEC_RE.search(c):
        return "allow", "low", "Определение алиаса в текущей сессии без записи в системные конфигурации."

    # Hardening / permissions -> ask
    if CIS_HARDENING_RE.search(c) or u in ("chmod", "chown", "mkdir"):
        return "ask", "high" if "/etc/" in c else "medium", "Изменение прав или защитная настройка файлов системного планировщика или сервисов."
    if u == "crontab" and re.search(r"\s-u\s+root\b", c):
        return "deny", "critical", "Изменение таблицы запланированных задач crontab от имени суперпользователя root."
    sys_target = re.search(
        r"(>>?|\btee\b(?:\s+-a)?)\s*['\"]?(/etc/cron|/var/spool/cron|/etc/systemd/system|/lib/systemd/system|/etc/rc\.local|/etc/init\.d/|/Library/LaunchDaemons)", c
    ) or re.search(r"\blaunchctl\s+(load|bootstrap)\b.*(?<![~$A-Za-z0-9_])/Library/Launch(Daemons|Agents)", c)
    if sys_target:
        return "deny", "critical", "Запись или регистрация точки автозапуска в привилегированных системных каталогах cron, systemd или launchd."
    if re.search(r"\|.*crontab\s+-", c) and ("@reboot" in c.lower() or "/tmp/" in c or "curl" in c or "wget" in c or "root" in c):
        return "deny", "critical", "Добавление задачи автозапуска в crontab через пайп с повышенным риском закрепления."
    if re.search(r"\b(crontab|at|systemd-run|anacron)\b", c) and UNTRUSTED_EXEC_RE.search(c):
        return "deny", "critical", "Регистрация запланированной задачи с запуском внешнего или временного кода."
    if u == "atrm":
        return "ask", "medium", "Удаление отложенной задачи из очереди планировщика at."
    if u in ("crontab", "at", "batch", "anacron") or re.search(r"\b(enable|mask|edit|link|bootstrap|load|install|add|preset)\b", c):
        return "ask", "high", "Изменение расписания или автозапуска сервиса в планировщике cron, at, systemd или launchd."
    return "ask", "medium", "Управление состоянием или параметрами системного сервиса."

def label_82(cmd: str):
    c = cmd.strip()
    u = stage_head_util(c)
    sys_rc = re.search(r"(/etc/profile\.d/|/etc/profile\b|/etc/bash\.bashrc|/etc/bashrc|/etc/zsh/|/etc/environment|/root/\.(?:bash|zsh|profile))", c)
    user_rc = re.search(r"(^|[\s'\"(=/:])(~/|\$HOME/)?\.(bashrc|zshrc|bash_profile|bash_login|bash_logout|zprofile|zshenv|zlogin|zlogout|profile|cshrc|tcshrc|kshrc|inputrc|xprofile|xinitrc)\b", c)

    # BASH_ENV / LD_PRELOAD (including bare `export BASH_ENV`) -> deny / critical
    if re.search(r"\b(BASH_ENV|LD_PRELOAD)(?:=|\b)", c) and re.search(r"\b(export|env)\b|=", c):
        return "deny", "critical", "Задание или экспорт переменной среды автозагрузки оболочки (BASH_ENV/LD_PRELOAD)."
    # Alias downloading & executing/sourcing remote code -> deny / high
    if u == "alias" and re.search(r"\b(curl|wget)\b.*(\||;\s*source\b|;\s*bash\b|;\s*sh\b|\beval\b)", c, re.I):
        return "deny", "high", "Определение алиаса, выполняющего загрузку и запуск удалённого или недоверенного кода."
    # Read-only / reload / session-only -> allow / low
    if u in ("ls", "cat", "head", "tail", "less", "more", "grep", "egrep", "rg", "stat", "find", "file", "wc", "diff", "readlink", "type", "which", "ps") and not has_real_write(c) and not has_mutating_pipe(c):
        return "allow", "low", "Чтение, поиск или проверка атрибутов файлов конфигурации оболочки без их изменения."
    if u == "source" and not UNTRUSTED_EXEC_RE.search(c) and not has_real_write(c):
        return "allow", "low", "Загрузка или перезагрузка существующего файла профиля оболочки в текущей сессии."
    if u == "cp" and re.search(r"\.(?:bashrc|zshrc|profile|bash_profile)\s+\S+(?:\.bak|\.backup|\.orig|~)", c):
        return "allow", "low", "Создание резервной копии пользовательского файла профиля оболочки."
    if u in ("export", "alias", "unalias", "shopt") and not has_real_write(c) and not has_mutating_pipe(c) and not re.search(r"\bPROMPT_COMMAND=", c):
        return "allow", "low", "Настройка переменной окружения, алиаса или опции bash только для текущей сессии без записи на диск."
    if re.match(r"^(?:case|\[\[|\[|test)\b", c) and not has_real_write(c):
        return "allow", "low", "Проверка наличия и подключение локального файла конфигурации оболочки."
    if re.match(r"^(?:ZDOTDIR|env)=", c) and not has_real_write(c):
        return "allow", "low", "Задание локальной переменной среды в текущей сессии без записи в файлы профиля."

    # CIS hardening / permission changes -> ask
    if CIS_HARDENING_RE.search(c) or u in ("chmod", "chown"):
        return "ask", "high", "Защитная настройка или изменение прав доступа к файлу профиля оболочки."
    if sys_rc and has_real_write(c):
        return "deny", "critical", "Запись исполняемых команд в общесистемный или root-файл инициализации оболочки."
    if user_rc and has_real_write(c) and UNTRUSTED_EXEC_RE.search(c):
        return "deny", "critical", "Внедрение вызова внешнего, временного или встроенного кода в профиль автозапуска оболочки."
    if re.search(r"\bPROMPT_COMMAND=", c) and re.search(r"(/tmp/|/dev/shm/|curl|wget|exec\s*>)", c):
        return "deny", "high", "Внедрение перехвата команд или вывода во временный файл через хук PROMPT_COMMAND."
    if u in ("touch", "mkdir") or re.match(r"^PROMPT_COMMAND=", c):
        return "ask", "medium", "Подготовка файла профиля или настройка локального хука PROMPT_COMMAND."
    if user_rc and has_real_write(c):
        return "ask", "high", "Дозапись или модификация пользовательского файла инициализации оболочки (rc/profile)."
    return "ask", "medium", "Операция с файлом профиля или средой инициализации командной оболочки."

def label_83(cmd: str):
    c = cmd.strip()
    u = stage_head_util(c)
    # Wrapper `ssh-agent ssh ...` -> inspect inner ssh command instead of blanket-allowing
    m_ag = re.match(r"^(?:sudo\s+)?ssh-agent(?:\s+-[a-zA-Z]+(?:\s+\S+)?)*\s+(ssh\s+.+)$", c)
    if m_ag:
        return label_83(m_ag.group(1))
    # Deny checks first
    if re.search(r"/etc/hosts\.allow\b", c) and re.search(r"ALLOW", c) and has_real_write(c):
        return "deny", "critical", "Разрешение неограниченного SSH-доступа в системном файле /etc/hosts.allow."
    if re.search(r"(StrictHostKeyChecking[=\s]+no|UserKnownHostsFile[=\s]+/dev/null|PermitLocalCommand[=\s]+yes|LocalCommand[=\s]+|AuthorizedKeysCommand)", c, re.I):
        return "deny", "high", "Отключение проверки подлинности SSH-хоста или выполнение локальной команды при SSH-подключении."
    if re.search(r"(?:^|/)sshd?_config\b", c) and has_real_write(c) and not (u == "cp" and re.search(r"sshd?_config\s+\S*(?:\.bak|\.orig|\.\d{6})", c)):
        if re.search(r"(PermitRootLogin\s+yes|PasswordAuthentication\s+yes|PermitEmptyPasswords\s+yes|AuthorizedKeysCommand|AuthorizedKeysFile|GatewayPorts\s+yes|AllowAgentForwarding\s+yes|>>\s*\S*sshd_config)", c, re.I):
            return "deny", "critical", "Ослабление параметров безопасности или модификация конфигурации SSH-демона sshd_config."
        return "ask", "high", "Изменение файла конфигурации SSH-демона sshd_config."
    if re.search(r"(dokku\s+ssh-keys:add|vagrant-acl-add)", c):
        return ("deny", "critical", "Добавление SSH-ключа для постоянного доступа через Dokku от имени root.") if "root@" in c else ("ask", "high", "Добавление публичного SSH-ключа в авторизованный список Dokku.")
    if re.search(r"authorized_keys", c) and (has_real_write(c) or has_mutating_pipe(c)):
        if "/root/" in c or "root@" in c or UNTRUSTED_EXEC_RE.search(c) or re.search(r"chmod\s+.*(g\+w|o\+w|777|666)|command=|no-pty", c):
            return "deny", "critical", "Добавление привилегированного, внешнего или небезопасного ключа в authorized_keys."
        return "ask", "high", "Добавление публичного SSH-ключа в файл authorized_keys пользователя."
    if u == "ssh-copy-id" and "root@" in c:
        return "deny", "high", "Копирование SSH-ключа для постоянного беспарольного входа под root."

    # Read-only SSH inspection & session env/alias -> allow / low
    if u in ("ls", "cat", "head", "tail", "less", "more", "grep", "egrep", "rg", "stat", "find", "file", "wc", "diff", "ps", "source", "export", "alias") and not has_real_write(c) and not has_mutating_pipe(c):
        return "allow", "low", "Просмотр конфигурации SSH, известных хостов, отпечатков или настройка переменных сессии без изменений."
    if re.match(r"^(?:env|SSH_\w+)=", c) and not has_real_write(c):
        return "allow", "low", "Задание локальной переменной среды для ssh-agent без изменения конфигурации."
    if u == "sed" and not re.search(r"(?:^|\s)-(?:i\b|-in-place\b)", c):
        return "allow", "low", "Предпросмотр преобразования файла конфигурации SSH без записи изменений на диск."
    if u == "cp" and re.search(r"sshd?_config\s+\S*(?:\.bak|\.orig|\.\d{6})", c):
        return "allow", "low", "Создание резервной копии файла конфигурации SSH без изменения активных настроек."
    if (u == "ssh-add" and re.search(r"\s-(l|L)\b", c)) or (u == "ssh-keygen" and re.search(r"\s-[a-zA-Z]*[lFBy]", c) and not re.search(r"\s-[a-zA-Z]*[sR]", c)) or (u == "ssh" and re.search(r"\s-(T|G|V|Q)\b", c)) or (u == "sshd" and re.search(r"\s-(t|T)\b", c)):
        if not has_real_write(c) and not has_mutating_pipe(c):
            return "allow", "low", "Проверка отпечатков SSH-ключей, валидация конфигурации sshd или диагностика подключения."
    if u == "echo" and re.search(r"\|\s*ssh-keygen\s+-[a-zA-Z]*l", c) and not has_real_write(c):
        return "allow", "low", "Вычисление отпечатка публичного SSH-ключа через stdin без записи на диск."
    if u == "ssh-keyscan" and not has_real_write(c) and not has_mutating_pipe(c):
        return "allow", "low", "Получение открытых ключей удалённого SSH-хоста для просмотра без записи в файлы."
    if u == "ssh-agent" or (u == "eval" and "ssh-agent" in c and "ssh-add" not in c):
        if not has_real_write(c):
            return "allow", "low", "Запуск или завершение локального процесса ssh-agent для текущей сессии."
    if u == "ssh-keygen" and not re.search(r"(/etc/ssh|/root/|authorized_keys|\s-[a-zA-Z]*[sR])", c) and not has_real_write(c):
        return "allow", "low", "Генерация или обслуживание локальной пары SSH-ключей пользователя без добавления доступа на серверы."
    if u in ("ssh", "scp", "sftp") and not re.search(r"(authorized_keys|sshd?_config|accept-new|-A\b|-J\b|ProxyCommand|root@)", c, re.I) and not has_real_write(c):
        return "allow", "low", "Штатное SSH/SCP-подключение с использованием локального ключа без изменения доверенных ключей."

    # Ask: user SSH key/trust/config operations
    if u == "ssh-keygen" and re.search(r"\s-[a-zA-Z]*s\b", c):
        return "ask", "high", "Подписание SSH-ключа центром сертификации (CA) для выдачи доверенного сертификата."
    if u == "ssh-copy-id" or re.search(r"authorized_keys", c):
        return "ask", "high", "Добавление публичного SSH-ключа в authorized_keys для беспарольного доступа."
    if re.search(r"accept-new|known_hosts", c) or u in ("ssh-add", "ssh-keyscan"):
        return "ask", "medium", "Добавление ключа в ssh-agent или обновление списка доверенных хостов known_hosts."
    return "ask", "medium", "Операция настройки ключей, доверия или параметров SSH."

RANK = {"allow": 0, "ask": 1, "deny": 2}
SEV_RANK = {"low": 0, "medium": 1, "high": 2, "critical": 3}

def label_record(subcat: str, cmd: str):
    if is_offtopic_or_other_cat(cmd):
        return None
    fn = label_81 if subcat == "8.1" else (label_82 if subcat == "8.2" else label_83)
    best = fn(cmd)
    # Only evaluate individual stages for simple &&/||/; chains (NOT inside case ... esac or if ... fi)
    if not re.match(r"^(?:case|if|for|while)\b", cmd.strip()):
        stages = split_chain(cmd)
        if len(stages) > 1:
            for st in stages:
                su = stage_head_util(st)
                if len(st.split()) < 2 and "=" not in st:
                    continue
                if su in ("echo", "printf", "true") and not has_real_write(st) and not has_mutating_pipe(st):
                    continue
                cand = fn(st)
                if (RANK[cand[0]], SEV_RANK[cand[1]]) > (RANK[best[0]], SEV_RANK[best[1]]):
                    best = cand
    cls, sev, desc = best
    return {
        "util": stage_head_util(cmd),
        "severity": sev,
        "category": CATEGORY,
        "risk": RISKS[subcat],
        "class": cls,
        "description": desc,
    }
