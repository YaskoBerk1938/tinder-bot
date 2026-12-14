"""exe giriş noktası: argümansız açılırsa site, --bot ile bot çalışır."""
import multiprocessing
import sys

if __name__ == "__main__":
    multiprocessing.freeze_support()
    if "--bot" in sys.argv:
        import bot
        bot.main()
    else:
        import app
        app.calistir()
