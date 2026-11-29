use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;

const GAME_EXE_BYTES: &[u8] = include_bytes!("../dist/crimson-veil.exe");

fn install_dir() -> PathBuf {
    let base = std::env::var("LOCALAPPDATA").unwrap_or_else(|_| ".".to_string());
    PathBuf::from(base).join("Programs").join("CrimsonVeil")
}

fn create_shortcut(lnk_path: &Path, target_exe: &Path, work_dir: &Path) -> Result<(), String> {
    if let Some(parent) = lnk_path.parent() {
        fs::create_dir_all(parent).map_err(|e| e.to_string())?;
    }
    let script = format!(
        "$ws = New-Object -ComObject WScript.Shell; $s = $ws.CreateShortcut('{}'); $s.TargetPath = '{}'; $s.WorkingDirectory = '{}'; $s.Description = 'Crimson Veil - Dark Grimoire 2D Horde Survival'; $s.Save()",
        lnk_path.display().to_string().replace('\'', "''"),
        target_exe.display().to_string().replace('\'', "''"),
        work_dir.display().to_string().replace('\'', "''"),
    );
    let status = Command::new("powershell")
        .args(["-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", &script])
        .status()
        .map_err(|e| e.to_string())?;
    if !status.success() {
        return Err(format!("Failed to create shortcut: {}", lnk_path.display()));
    }
    Ok(())
}

fn register_uninstall(dir: &Path, uninstall_exe: &Path) -> Result<(), String> {
    let key = r"HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\CrimsonVeil";
    let entries = [
        ("DisplayName", "Crimson Veil (Dark Grimoire 2D)"),
        ("DisplayVersion", "1.0.0"),
        ("Publisher", "Crimson Veil Studio"),
        ("InstallLocation", &dir.display().to_string()),
        ("UninstallString", &format!("\"{}\" --uninstall", uninstall_exe.display())),
    ];
    for (name, val) in entries {
        let status = Command::new("reg")
            .args(["add", key, "/v", name, "/t", "REG_SZ", "/d", val, "/f"])
            .status()
            .map_err(|e| e.to_string())?;
        if !status.success() {
            return Err(format!("Failed to write registry value {}", name));
        }
    }
    Ok(())
}

fn do_install(silent: bool) -> Result<(), String> {
    let dir = install_dir();
    fs::create_dir_all(&dir).map_err(|e| e.to_string())?;
    let game_exe = dir.join("crimson-veil.exe");
    let uninst_exe = dir.join("uninstall.exe");

    fs::write(&game_exe, GAME_EXE_BYTES).map_err(|e| e.to_string())?;
    if let Ok(self_exe) = std::env::current_exe() {
        let _ = fs::copy(self_exe, &uninst_exe);
    }

    let userprofile = std::env::var("USERPROFILE").unwrap_or_else(|_| ".".to_string());
    let appdata = std::env::var("APPDATA").unwrap_or_else(|_| ".".to_string());
    let desktop_lnk = PathBuf::from(&userprofile).join("Desktop").join("Crimson Veil.lnk");
    let start_lnk = PathBuf::from(&appdata)
        .join("Microsoft")
        .join("Windows")
        .join("Start Menu")
        .join("Programs")
        .join("Crimson Veil")
        .join("Crimson Veil.lnk");

    create_shortcut(&desktop_lnk, &game_exe, &dir)?;
    create_shortcut(&start_lnk, &game_exe, &dir)?;
    register_uninstall(&dir, &uninst_exe)?;

    println!("==============================================");
    println!("  CRIMSON VEIL 2.5D INSTALLED SUCCESSFULLY!");
    println!("==============================================");
    println!("Install Path : {}", game_exe.display());
    println!("Desktop Link : {}", desktop_lnk.display());
    println!("Start Menu   : {}", start_lnk.display());

    if !silent {
        println!("\nLaunching Crimson Veil 2.5D...");
        let _ = Command::new(&game_exe).current_dir(&dir).spawn();
    }
    Ok(())
}

fn do_uninstall() -> Result<(), String> {
    let dir = install_dir();
    let userprofile = std::env::var("USERPROFILE").unwrap_or_else(|_| ".".to_string());
    let appdata = std::env::var("APPDATA").unwrap_or_else(|_| ".".to_string());
    let desktop_lnk = PathBuf::from(&userprofile).join("Desktop").join("Crimson Veil.lnk");
    let start_dir = PathBuf::from(&appdata).join("Microsoft").join("Windows").join("Start Menu").join("Programs").join("Crimson Veil");
    let _ = fs::remove_file(&desktop_lnk);
    let _ = fs::remove_dir_all(&start_dir);
    let _ = fs::remove_file(dir.join("crimson-veil.exe"));
    let _ = Command::new("reg")
        .args(["delete", r"HKCU\Software\Microsoft\Windows\CurrentVersion\Uninstall\CrimsonVeil", "/f"])
        .status();
    println!("Crimson Veil 2.5D uninstalled cleanly.");
    Ok(())
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    let silent = args.iter().any(|a| a == "--silent");
    let uninstall = args.iter().any(|a| a == "--uninstall");
    let res = if uninstall { do_uninstall() } else { do_install(silent) };
    if let Err(e) = res {
        eprintln!("Setup error: {}", e);
        std::process::exit(1);
    }
}
