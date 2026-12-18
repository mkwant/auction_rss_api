from camoucat import pkgman

LOCAL_ZIP = r"P:\Downloads\camoucat-159.0-beta.48-win.x86_64.zip"  # your manual download


def _local_download(file, url, *args, **kwargs):
    pkgman.rprint(f"Using local file instead of downloading {url}")
    with open(LOCAL_ZIP, "rb") as f:
        while chunk := f.read(1024 * 1024):
            file.write(chunk)
    file.seek(0)
    return file


pkgman.CamoucatFetcher.download_file = staticmethod(_local_download)
pkgman.CamoucatFetcher().install()
