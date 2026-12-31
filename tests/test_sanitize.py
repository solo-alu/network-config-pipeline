import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))

from sanitize import sanitize  # noqa: E402

# Fake values used only as test input. Lines that hold them carry a
# "gitleaks:allow" marker so the secret scan skips exactly those lines.
CASES = [
    ("enable secret 9 $9$FAKEhashvalue", "enable secret 9 <REDACTED>"),  # gitleaks:allow
    ("enable password 7 FAKE0822455D", "enable password 7 <REDACTED>"),  # gitleaks:allow
    ("username solo privilege 15 secret 9 $9$FAKEhash", "username solo privilege 15 secret 9 <REDACTED>"),  # gitleaks:allow
    ("username bob password 7 FAKE0822455D", "username bob password 7 <REDACTED>"),  # gitleaks:allow
    ("username al privilege 15 algorithm-type scrypt secret $9$FAKE", "username al privilege 15 algorithm-type scrypt secret <REDACTED>"),  # gitleaks:allow
    (" password FAKEcisco", " password <REDACTED>"),  # gitleaks:allow
    (" key-string FAKEkey", " key-string <REDACTED>"),  # gitleaks:allow
    ("snmp-server community FAKEcomm RO 10", "snmp-server community <REDACTED> RO 10"),  # gitleaks:allow
    ("tacacs-server key 7 FAKE1234", "tacacs-server key 7 <REDACTED>"),  # gitleaks:allow
    ("radius-server host 10.0.0.5 key FAKEkey", "radius-server host 10.0.0.5 key <REDACTED>"),  # gitleaks:allow
    (" key 7 FAKE1234", " key 7 <REDACTED>"),  # gitleaks:allow
    ("ip ftp password FAKEftp", "ip ftp password <REDACTED>"),  # gitleaks:allow
    (" ip ospf authentication-key FAKEkey", " ip ospf authentication-key <REDACTED>"),  # gitleaks:allow
    (" ip ospf message-digest-key 1 md5 FAKEkey", " ip ospf message-digest-key 1 md5 <REDACTED>"),  # gitleaks:allow
    (" neighbor 10.1.1.2 password FAKEbgp", " neighbor 10.1.1.2 password <REDACTED>"),  # gitleaks:allow
    ("crypto isakmp key FAKEpsk address 0.0.0.0", "crypto isakmp key <REDACTED> address 0.0.0.0"),  # gitleaks:allow
    (" pre-shared-key local FAKEpsk", " pre-shared-key local <REDACTED>"),  # gitleaks:allow
    ("crypto keyring KR\n pre-shared-key address 0.0.0.0 0.0.0.0 key FAKEpsk", "crypto keyring KR\n pre-shared-key address 0.0.0.0 0.0.0.0 key <REDACTED>"),  # gitleaks:allow
    (" standby 1 authentication md5 key-string FAKEkey", " standby 1 authentication md5 key-string <REDACTED>"),  # gitleaks:allow
    (" standby 1 authentication FAKEtext", " standby 1 authentication <REDACTED>"),  # gitleaks:allow
    (" vrrp 1 authentication text FAKEtext", " vrrp 1 authentication text <REDACTED>"),  # gitleaks:allow
    (" ppp chap password 0 FAKEchap", " ppp chap password 0 <REDACTED>"),  # gitleaks:allow
    ("ntp authentication-key 1 md5 FAKEntp 7", "ntp authentication-key 1 md5 <REDACTED> 7"),  # gitleaks:allow
    (" wpa-psk ascii 0 FAKEpsk", " wpa-psk ascii 0 <REDACTED>"),  # gitleaks:allow
    ("snmp-server host 10.0.0.9 version 2c FAKEcomm", "snmp-server host 10.0.0.9 version 2c <REDACTED>"),  # gitleaks:allow
    ("snmp-server host 10.0.0.9 FAKEcomm", "snmp-server host 10.0.0.9 <REDACTED>"),  # gitleaks:allow
    (
        "snmp-server user ops grp v3 auth sha FAKEauth priv aes 128 FAKEpriv",  # gitleaks:allow
        "snmp-server user ops grp v3 auth sha <REDACTED> priv aes 128 <REDACTED>",
    ),
]


@pytest.mark.parametrize("raw,expected", CASES)
def test_redacts_secret_and_keeps_rest_of_line(raw, expected):
    assert sanitize(raw) == expected + "\n"


def test_leaves_non_secret_lines_alone():
    raw = (
        "hostname r1\nservice password-encryption\npassword encryption aes\nkey chain OSPF\n key 1\n"
        "interface Ethernet0/3\n ip address 10.0.0.1 255.255.255.0\n"
    )
    assert sanitize(raw) == raw


def test_drops_certificate_blocks_serials_macs_and_location():
    raw = (
        "crypto pki trustpoint TP-self-signed-1\n enrollment selfsigned\n"
        "crypto pki certificate chain TP-self-signed-1\n certificate self-signed 01\n  3082ABCD\n  \tquit\n"
        "license udi pid ISR4321/K9 sn FDO12345678\n"
        "interface Vlan99\n mac-address 0011.2233.4455\n"
        "snmp-server location 123 Example St\n"
        "hostname r1\n"
    )
    out = sanitize(raw)
    for leaked in ("3082ABCD", "FDO12345678", "0011.2233.4455", "Example St", "TP-self-signed"):
        assert leaked not in out
    assert "hostname r1" in out


def test_is_idempotent():
    raw = "\n".join(r for r, _ in CASES) + "\n"
    once = sanitize(raw)
    assert sanitize(once) == once
