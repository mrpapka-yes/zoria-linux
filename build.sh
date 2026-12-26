#!/usr/bin/env bash
# Збирає ISO Zoria. Запускати на Arch Linux: sudo ./build.sh
# Основа — офіційний профіль releng з пакета archiso, тому формат завжди актуальний.
set -euo pipefail

ROOT=$(cd "$(dirname "$0")" && pwd)
RELENG=${RELENG:-/usr/share/archiso/configs/releng}
WORK=${WORK:-$ROOT/work}
OUT=${OUT:-$ROOT/out}
PROFILE=$WORK/profile

[[ -d $RELENG ]] || { echo "Встановіть archiso: pacman -S archiso" >&2; exit 1; }

rm -rf "$WORK"
mkdir -p "$PROFILE" "$OUT"
cp -a "$RELENG/." "$PROFILE/"
FS=$PROFILE/airootfs

# Пакети
sed -e 's/#.*//' -e '/^[[:space:]]*$/d' "$ROOT/packages/desktop.txt" >> "$PROFILE/packages.x86_64"
sort -u -o "$PROFILE/packages.x86_64" "$PROFILE/packages.x86_64"

# Файли: спільні + лише для live + копія для інсталятора
cp -r "$ROOT/overlay/." "$FS/"
cp -r "$ROOT/live/." "$FS/"
mkdir -p "$FS/usr/local/share/zoria"
cp -r "$ROOT/overlay" "$ROOT/packages" "$FS/usr/local/share/zoria/"

# neofetch = fastfetch
mkdir -p "$FS/usr/local/bin"
ln -sf /usr/bin/fastfetch "$FS/usr/local/bin/neofetch"

# Служби: NetworkManager замість networkd + iwd з releng
SYSD=$FS/etc/systemd/system
find "$SYSD" \( -name 'systemd-networkd*' -o -name 'iwd.service' -o -name 'sshd.service' \
    -o -name 'dbus-org.freedesktop.network1.service' \) \( -type l -o -type f \) -delete

enable() {  # enable <unit> <target.wants>
    mkdir -p "$SYSD/$2"
    ln -sf "/usr/lib/systemd/system/$1" "$SYSD/$2/$1"
}
enable NetworkManager.service multi-user.target.wants
enable bluetooth.service bluetooth.target.wants
enable power-profiles-daemon.service graphical.target.wants
enable earlyoom.service multi-user.target.wants
enable cups.socket sockets.target.wants
mkdir -p "$SYSD/graphical.target.wants"
ln -sf /etc/systemd/system/zoria-live-setup.service "$SYSD/graphical.target.wants/"
ln -sf /usr/lib/systemd/system/plasmalogin.service "$SYSD/display-manager.service"
ln -sf /usr/lib/systemd/system/graphical.target "$SYSD/default.target"

# Назва образу та меню завантаження
cat >> "$PROFILE/profiledef.sh" <<'EOF'

# Zoria
iso_name="zoria"
iso_publisher="Zoria Linux"
iso_application="Zoria Linux Live"
file_permissions["/usr/local/bin/zoria-install"]="0:0:755"
file_permissions["/usr/local/bin/zoria-live-setup"]="0:0:755"
EOF
for dir in efiboot syslinux grub; do
    if [[ -d $PROFILE/$dir ]]; then
        { grep -rl 'Arch Linux' "$PROFILE/$dir" || true; } | xargs -r sed -i 's/Arch Linux/Zoria Linux/g'
    fi
done

[[ ${PREPARE_ONLY:-0} == 1 ]] && { echo "Профіль готовий: $PROFILE"; exit 0; }

[[ $EUID -eq 0 ]] || { echo "Потрібні права root: sudo ./build.sh" >&2; exit 1; }
mkarchiso -v -w "$WORK/iso" -o "$OUT" "$PROFILE"
(cd "$OUT" && sha256sum ./*.iso > SHA256SUMS)
echo "Готово: $OUT"
