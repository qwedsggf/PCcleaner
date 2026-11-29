import argparse
import os
import shutil
import sys
import tempfile
from pathlib import Path

def human(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"

def get_targets() -> list[Path]:
    """Собираем типовые места для мусора (Windows/Linux/macOS)."""
    targets = []

    # системный temp
    targets.append(Path(tempfile.gettempdir()))

    if sys.platform == "win32":
        local = Path(os.environ.get("LOCALAPPDATA", ""))
        targets += [
            local / "Temp",
            local / "Microsoft" / "Windows" / "INetCache",
            Path(os.environ.get("WINDIR", "C:/Windows")) / "Temp",
        ]
        # корзина
        targets.append(Path(os.environ.get("SYSTEMDRIVE", "C:")) / "$Recycle.Bin")
    elif sys.platform == "darwin":
        targets += [
            Path.home() / "Library" / "Caches",
            Path.home() / ".Trash",
        ]
    else:  # linux
        targets += [
            Path("/tmp"),
            Path.home() / ".cache",
            Path.home() / ".local" / "share" / "Trash",
        ]

    return [t for t in targets if t.exists()]

def dir_size(path: Path) -> int:
    total = 0
    for root, _, files in os.walk(path, onerror=lambda e: None):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return total

def clean_dir(path: Path, dry_run: bool) -> int:
    freed = 0
    for item in path.iterdir():
        try:
            if item.is_file() or item.is_symlink():
                size = item.stat().st_size
                if not dry_run:
                    item.unlink()
                freed += size
            elif item.is_dir():
                size = dir_size(item)
                if not dry_run:
                    shutil.rmtree(item, ignore_errors=True)
                freed += size
        except (OSError, PermissionError):
            continue
    return freed

def main() -> None:
    p = argparse.ArgumentParser(prog="pccleaner", description="Clean temp, caches and trash. Free disk space.")
    p.add_argument("--dry-run", action="store_true", help="Show what would be deleted")
    p.add_argument("--yes", "-y", action="store_true", help="Skip confirmation")
    args = p.parse_args()

    targets = get_targets()
    if not targets:
        print("Nothing to clean.")
        return

    print("Будут очищены:")
    total_est = 0
    for t in targets:
        size = dir_size(t)
        total_est += size
        print(f"  {t}  (~{human(size)})")
    print(f"\nПримерно освободится: {human(total_est)}")

    if args.dry_run:
        print("\n[dry-run] Ничего не удалено.")
        return

    if not args.yes:
        ans = input("\nУдалить? [y/N] ").strip().lower()
        if ans not in ("y", "yes", "д", "да"):
            print("Отменено.")
            return

    total_freed = 0
    for t in targets:
        freed = clean_dir(t, dry_run=False)
        total_freed += freed
        print(f"Очищено: {t}  ({human(freed)})")

    print(f"\nГотово. Освобождено: {human(total_freed)}")

if __name__ == "__main__":
    main()
  
