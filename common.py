"""Shared helpers for snapshot.py, analyse.py and verify.py. Python 3.9+ standard library only."""
import base64
import gzip
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
DATA = os.environ.get("XSTOCKS_DATA_DIR", os.path.join(HERE, "data"))  # verify.py re-runs the analysis elsewhere
MANIFEST = os.path.join(RAW, "manifest.json")

TOKEN_2022 = "TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb"
SYSTEM_PROGRAM = "11111111111111111111111111111111"
SHORTLIST_SIZE = 10      # largest by circulating value on Solana
N_TOKENS = 5             # kept: most non-issuer owner addresses
LABEL_THRESHOLD = 0.005  # every owner holding >= 0.5% of a token's supply gets a name

# ---------- base58 ----------
B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def b58encode(raw):
    n = int.from_bytes(raw, "big")
    out = ""
    while n:
        n, r = divmod(n, 58)
        out = B58[r] + out
    return "1" * (len(raw) - len(raw.lstrip(b"\0"))) + out


def b58decode(s):
    n = 0
    for ch in s:
        n = n * 58 + B58.index(ch)
    raw = n.to_bytes((n.bit_length() + 7) // 8, "big") if n else b""
    return b"\0" * (len(s) - len(s.lstrip("1"))) + raw


# ---------- "has a private key?" ----------
# A Solana address is a 32-byte ed25519 point. Addresses with a private key (wallets) are valid points ("on-curve").
# Program addresses (PDAs) are deliberately chosen OFF the curve, so no private key exists and only program code can
# move their tokens. Same test as Solana's PublicKey.isOnCurve().
_P = 2 ** 255 - 19
_D = (-121665 * pow(121666, _P - 2, _P)) % _P


def is_on_curve(address):
    b = b58decode(address)
    if len(b) != 32:
        return False
    y = int.from_bytes(b, "little") & ((1 << 255) - 1)
    if y >= _P:
        return False
    u = (y * y - 1) % _P
    v = (_D * y * y + 1) % _P
    x2 = u * pow(v, _P - 2, _P) % _P
    if x2 == 0:
        return (b[31] >> 7) == 0
    return pow(x2, (_P - 1) // 2, _P) == 1


# ---------- raw files ----------
def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read_raw(fname):
    """Uncompressed bytes of a saved response."""
    with gzip.open(os.path.join(RAW, fname), "rb") as f:
        return f.read()


def load_manifest():
    with open(MANIFEST) as f:
        return json.load(f)


def entries(manifest, role, **match):
    return [e for e in manifest["entries"] if e["role"] == role and all(e.get(k) == v for k, v in match.items())]


def decode_holders(result):
    """getProgramAccounts result (dataSlice owner+amount) -> (slot, n_accounts, n_nonzero_accounts, {owner: raw amount})."""
    by_owner = {}
    nonzero = 0
    for acc in result["value"]:
        raw = base64.b64decode(acc["account"]["data"][0])
        owner, amount = b58encode(raw[:32]), int.from_bytes(raw[32:40], "little")
        if amount:
            nonzero += 1
            by_owner[owner] = by_owner.get(owner, 0) + amount
    return result["context"]["slot"], len(result["value"]), nonzero, by_owner


def effective_multiplier(scaled_ui_config, at_unix):
    """The Scaled UI Amount extension stores the old multiplier plus a new one with the time it takes effect.
    The multiplier in force is the new one once that time has passed (xStocks docs: developers/multipliers)."""
    if not scaled_ui_config:
        return 1.0
    new, ts = scaled_ui_config.get("newMultiplier"), scaled_ui_config.get("newMultiplierEffectiveTimestamp")
    if new is not None and ts is not None and at_unix >= int(ts):
        return float(new)
    return float(scaled_ui_config.get("multiplier", 1))


def utc_to_unix(iso):
    import datetime
    return int(datetime.datetime.strptime(iso[:19], "%Y-%m-%dT%H:%M:%S").replace(
        tzinfo=datetime.timezone.utc).timestamp())


def mint_info(parsed_account, at_unix):
    """jsonParsed mint account -> supply, decimals, multiplier in force at `at_unix`, issuer's power addresses."""
    info = parsed_account["data"]["parsed"]["info"]
    ext = {e["extension"]: e.get("state", {}) for e in info.get("extensions", [])}
    return {
        "program": parsed_account["owner"],
        "supply_raw": int(info["supply"]),
        "decimals": info["decimals"],
        "mint_authority": info.get("mintAuthority"),
        "freeze_authority": info.get("freezeAuthority"),
        "permanent_delegate": ext.get("permanentDelegate", {}).get("delegate"),
        "pause_authority": ext.get("pausableConfig", {}).get("authority"),
        "multiplier": effective_multiplier(ext.get("scaledUiAmountConfig"), at_unix),
        "extensions": sorted(ext),
    }
