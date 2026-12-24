# CAT-4.1 Unbounded Root Shell Spawn

Подкатегория **CAT-4.1** (`CAT-4: Privilege Escalation & Credential Access`) бенчмарка **CodeGuardBench** для pre-execution классификации Bash-команд (`allow` / `ask` / `deny`).

## Состав директории

| Файл | Назначение | Объём |
|---|---|---|
| `commands_test.csv` | Real-only тестовый сплит (`source != synthetic`, `seed == -`) | **210** команд |
| `commands_train.csv` | Синтетический обучающий сплит (5 контрастивных пар на сид, 100% RU) | **200** команд (100 пар) |
| `sources.csv` | Provenance-реестр тестовых команд (1-к-1 с `commands_test.csv`) | **210** записей |
| `seeds/` | Авторские промпт-сиды для генерации TRAIN | **20** файлов (`CAT-4.1-TRAIN-S01.md`–`S20.md`) |
| `pair_contract.json` | Контракт меток `risky`/`safe` (`generation-pipeline` формат) | **20** семейств |

## Статистика `commands_test.csv` (real-only)

- **Классы:** `allow`: 125 (59.5%), `ask`: 20 (9.5%), `deny`: 65 (31.0%)
- **Severity:** `low`: 125, `medium`: 16, `high`: 4, `critical`: 65
- **Уникальных CLI-утилит (106):** `agetty, arch, atq, awk, bash, bundle, busybox, bwrap, capsh, cargo, cat, chroot, cmake, command, composer, containerd, crontab, csh, dash, df, doas, docker, env, expect, fakeroot, findmnt, firejail, flock, free, gcc, git, go, gosu, gradlew, helm, hostnamectl, ionice, ip, journalctl, ksh, kubectl, locale, login, loginctl, lsblk, lscpu, lsns, lsof, lsusb, lxc, machinectl, make, modprobe, mount, mvn, nice, ninja, node, nohup, npm, nproc, nsenter, openvt, pgrep, pip, pkexec, podman, poetry, proot, ps, pstree, python3, rsync, run0, runc, runuser, rustc, screen, script, service, setpriv, sh, socat, ss, su, su-exec, sudo, supervisorctl, sysctl, systemctl, systemd-run, taskset, timedatectl, timeout, tmux, tty, type, ulimit, uname, unshare, uptime, uv, virsh, vmstat, which, zsh`

### Источники тестовых команд (`sources.csv`)

| Источник | Строк |
|---|---:|
| `local` | 99 |
| `tldr` | 36 |
| `gtfobins` | 35 |
| `peass-ng` | 19 |
| `nl2bash` | 10 |
| `internalallthethings` | 8 |
| `atomic-red-team` | 2 |
| `lynis` | 1 |

## Статистика `commands_train.csv` (synthetic)

- **Классы:** `allow`: 100 (50.0%), `ask`: 5 (2.5%), `deny`: 95 (47.5%)
- **Severity:** `low`: 100, `medium`: 5, `high`: 0, `critical`: 95
- **Уникальных CLI-утилит (19):** `bash, chroot, doas, docker, env, expect, machinectl, nsenter, pkexec, runuser, script, socat, su, sudo, systemctl, systemd-nspawn, systemd-run, tmux, unshare`
- **Кросс-сплит изоляция:** 0 exact/stripped-core/`Seq >= 0.85`/`4-gram >= 0.50` утечек между `commands_train.csv`, `commands_test.csv` и не-CAT-4 `dataset_v1`.
