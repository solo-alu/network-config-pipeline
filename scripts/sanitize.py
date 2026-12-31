"""Remove secrets and identifying details from Cisco IOS/IOS XE configs.

Secret values are replaced with <REDACTED>; the rest of each line is kept.
Certificate blocks, license serial numbers, MAC addresses and SNMP
location/contact lines are dropped.

Usage: python3 scripts/sanitize.py < raw-config > sanitized-config
"""
import re
import sys

R = "<REDACTED>"
TYPE = r"(?:\d+\s+)?"  # optional encryption type: 0, 5, 7, 8, 9 ...

# Each pattern captures (before)(secret)(after); only the secret is replaced.
SECRET_PATTERNS = [
    # enable secret/password, username ... secret/password (any options before)
    re.compile(rf"^(\s*enable (?:algorithm-type \S+ )?(?:secret|password) {TYPE})(\S+)(.*)$"),
    re.compile(rf"^(\s*username \S+ .*?(?:secret|password) {TYPE})(\S+)(.*)$"),
    # line/console passwords and key-chain keys
    re.compile(rf"^(\s*password {TYPE})(?!encryption aes$)(\S+)(.*)$"),
    re.compile(rf"^(\s*key-string {TYPE})(\S+)(.*)$"),
    # SNMP community (keep RO/RW and ACL), SNMPv3 auth/priv keys
    re.compile(r"^(\s*snmp-server community )(\S+)(.*)$"),
    re.compile(r"^(\s*snmp-server user .*? auth \S+ )(\S+)(.*)$"),
    # AAA servers
    re.compile(rf"^(\s*(?:tacacs-server|radius-server) (?:host \S+ )?key {TYPE})(\S+)(.*)$"),
    # "key" inside "tacacs server" / "radius server" blocks (not a key-chain key ID)
    re.compile(r"^(\s+key \d+ )(\S+)(.*)$"),
    re.compile(r"^(\s+key )(?!chain\b)(\D\S*)(.*)$"),
    # FTP, OSPF, BGP, IKE
    re.compile(rf"^(\s*ip ftp password {TYPE})(\S+)(.*)$"),
    re.compile(rf"^(\s*ip ospf authentication-key {TYPE})(\S+)(.*)$"),
    re.compile(rf"^(\s*ip ospf message-digest-key \d+ md5 {TYPE})(\S+)(.*)$"),
    re.compile(rf"^(\s*neighbor \S+ password {TYPE})(\S+)(.*)$"),
    re.compile(rf"^(\s*crypto isakmp key {TYPE})(\S+)(.*)$"),
    re.compile(rf"^(\s*pre-shared-key address \S+(?: \S+)? key {TYPE})(\S+)(.*)$"),
    re.compile(rf"^(\s*pre-shared-key (?:local |remote )?{TYPE})(\S+)(.*)$"),
    # HSRP/VRRP authentication, PPP CHAP/PAP, NTP keys, wireless PSK
    re.compile(rf"^(\s*standby \d+ authentication (?:md5 key-string |text )?{TYPE})(\S+)(.*)$"),
    re.compile(rf"^(\s*vrrp \d+ authentication (?:md5 key-string |text )?{TYPE})(\S+)(.*)$"),
    re.compile(rf"^(\s*ppp (?:chap|pap) (?:password|sent-username \S+ password) {TYPE})(\S+)(.*)$"),
    re.compile(rf"^(\s*ntp authentication-key \d+ md5 {TYPE})(\S+)(.*)$"),
    re.compile(rf"^(\s*wpa-psk (?:ascii|hex) {TYPE})(\S+)(.*)$"),
    # SNMP trap/inform host: community comes after the optional version
    re.compile(r"^(\s*snmp-server host \S+ (?:(?:traps|informs) )?(?:version (?:1|2c|3 \S+) )?)(\S+)(.*)$"),
]
# SNMPv3 privacy key comes after "priv <algo> [bits]"
SNMP_PRIV = re.compile(r"(\spriv \S+ (?:\d+ )?)(\S+)")

DROP_BLOCK = re.compile(r"^crypto pki (trustpoint|certificate chain)\b")
DROP_LINE = re.compile(r"^\s*(license udi\b|mac-address\b|snmp-server (location|contact)\b)")


def sanitize_line(line: str) -> str:
    for pattern in SECRET_PATTERNS:
        m = pattern.match(line)
        if m:
            line = f"{m.group(1)}{R}{m.group(3)}"
            break
    if line.lstrip().startswith("snmp-server user"):
        line = SNMP_PRIV.sub(lambda m: m.group(1) + R, line)
    return line


def sanitize(text: str) -> str:
    out, skipping = [], False
    for line in text.splitlines():
        if skipping:
            if line.startswith((" ", "\t")):
                continue
            skipping = False
        if DROP_BLOCK.match(line):
            skipping = True
            continue
        if DROP_LINE.match(line):
            continue
        out.append(sanitize_line(line))
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    sys.stdout.write(sanitize(sys.stdin.read()))
