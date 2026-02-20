def check_moviepy_available() -> bool:
    """Return True if moviepy and imageio-ffmpeg are importable."""
    try:
        import moviepy  # noqa: F401
        import imageio_ffmpeg  # noqa: F401
        return True
    except ImportError:
        return False


def get_moviepy_version() -> str:
    """Return the moviepy version string."""
    try:
        import moviepy
        return f"moviepy {moviepy.__version__}"
    except ImportError:
        return "moviepy not installed"
