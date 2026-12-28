#!/usr/bin/env python3
"""Turn a clean RustDesk checkout into PCLE GoView.

usage: rebrand.py <rustdesk checkout> [--allow-no-key]

Every edit must match exactly once, so an upstream change stops the build
instead of quietly shipping a half-branded app.
"""
import base64, json, pathlib, re, shutil, sys

HERE = pathlib.Path(__file__).resolve().parent
UPSTREAM_KEY = "OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw="


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    root = pathlib.Path(args[0])
    cfg = json.loads((HERE / "goview.json").read_text(encoding="utf-8"))

    app = cfg["app_name"]
    # Used unquoted in `sc create`, and as the scheme of app links.
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9-]*", app):
        sys.exit("app_name: letters, digits and dashes only")
    if not re.fullmatch(r"[A-Za-z0-9.-]+", cfg["server"]):
        sys.exit("server: a plain host name, no port")
    key = cfg["server_public_key"].strip()
    if key:
        if len(base64.b64decode(key, validate=True)) != 32:
            sys.exit("server_public_key: not a valid key (see id_ed25519.pub on the server)")
    elif "--allow-no-key" in sys.argv:
        print("WARNING: no server key. Test build only, it cannot connect.")
        key = base64.b64encode(bytes(32)).decode()
    else:
        sys.exit("server_public_key is empty in goview.json")

    def edit(path, *pairs):
        f = root / path
        s = f.read_bytes().decode("utf-8")
        crlf = "\r\n" in s
        s = s.replace("\r\n", "\n")
        for old, new in pairs:
            if s.count(old) != 1:
                sys.exit(f"{path}: expected exactly one match, found {s.count(old)}: {old[:70]!r}")
            s = s.replace(old, new)
        f.write_bytes((s.replace("\n", "\r\n") if crlf else s).encode("utf-8"))
        print("edited", path)

    # Our server and key only; never fall back to RustDesk's public servers.
    edit("libs/hbb_common/src/config.rs",
         ('RwLock::new("RustDesk".to_owned())', f'RwLock::new("{app}".to_owned())'),
         ('&["rs-ny.rustdesk.com"]', f'&["{cfg["server"]}"]'),
         (f'RS_PUB_KEY: &str = "{UPSTREAM_KEY}"', f'RS_PUB_KEY: &str = "{key}"'))

    edit("src/common.rs", (
        "pub fn load_custom_client() {\n",
        f'''/// PCLE GoView defaults.
fn load_goview_defaults() {{
    *config::PROD_RENDEZVOUS_SERVER.write().unwrap() = "{cfg["server"]}".to_owned();
    // The person at the PC has to press Accept, until they choose otherwise in Settings.
    config::DEFAULT_SETTINGS
        .write()
        .unwrap()
        .insert(keys::OPTION_APPROVE_MODE.to_owned(), "click".to_owned());
    // The customer edition is the same program under another file name: it can only be helped,
    // it cannot connect to other computers.
    let is_support = std::env::var(PORTABLE_APPNAME_RUNTIME_ENV_KEY)
        .map(|exe| exe.to_lowercase().contains("goview-support"))
        .unwrap_or(false);
    if is_support {{
        config::HARD_SETTINGS
            .write()
            .unwrap()
            .insert("conn-type".to_owned(), "incoming".to_owned());
    }}
}}

pub fn load_custom_client() {{
    load_goview_defaults();
'''))

    # Windows file properties. The upstream copyright stays.
    edit("flutter/windows/runner/Runner.rc",
         ('"CompanyName", "Purslane Tech Pte. Ltd."', f'"CompanyName", "{cfg["company"]}"'),
         ('"RustDesk Remote Desktop"', f'"{cfg["display_name"]}"'),
         ('"ProductName", "RustDesk"', f'"ProductName", "{cfg["display_name"]}"'),
         ('"OriginalFilename", "rustdesk.exe"', f'"OriginalFilename", "{app}.exe"'))
    edit("libs/portable/Cargo.toml",
         ('ProductName = "RustDesk"', f'ProductName = "{cfg["display_name"]}"'),
         ('OriginalFilename = "rustdesk.exe"', f'OriginalFilename = "{app}.exe"'),
         ('FileDescription = "RustDesk Remote Desktop"', f'FileDescription = "{cfg["display_name"]}"'))

    # Home screen credit line.
    edit("flutter/lib/common.dart",
         ('translate("powered_by_me")', f'"{cfg["credit"]}"'),
         ("launchUrl(Uri.parse('https://rustdesk.com'));", f"launchUrl(Uri.parse('{cfg['website']}'));"))

    # Settings > About. The RustDesk credit and copyright notice stay here.
    edit("flutter/lib/desktop/pages/desktop_setting_page.dart",
         ("launchUrlString('https://rustdesk.com/privacy.html')", f"launchUrlString('{cfg['source_url']}')"),
         ("translate('Privacy Statement')", "'Source code (AGPL-3.0)'"),
         ("launchUrlString('https://rustdesk.com')", f"launchUrlString('{cfg['website']}')"),
         ("Purslane Tech Pte. Ltd.\\n$license", "Purslane Tech Pte. Ltd.\\nBased on RustDesk (AGPL-3.0)\\n$license"))

    for src, dst in {
        "icon.ico": ["res/icon.ico", "flutter/windows/runner/resources/app_icon.ico"],
        "tray-icon.ico": ["res/tray-icon.ico"],
        "icon.png": ["res/icon.png", "flutter/assets/icon.png"],
        "logo_light.png": ["flutter/assets/logo_light.png", "flutter/assets/logo.png"],
        "logo_dark.png": ["flutter/assets/logo_dark.png"],
    }.items():
        for d in dst:
            shutil.copyfile(HERE / "brand" / src, root / d)
    print("done:", cfg["display_name"], "->", cfg["server"])


main()
