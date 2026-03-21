from datetime import datetime
import os
import telegram
from paths import VIDEOS_DIR

BOT_TOKEN = os.getenv("SEC_CAM_BOT_TOKEN", "token")
CHAT_ID = os.getenv("SEC_CAM_CHAT_ID", "id")
bot = telegram.Bot(BOT_TOKEN)


def sendVideo(filename, alert_label="motion"):
    if filename is None:
        return

    fpath = VIDEOS_DIR / filename
    if not fpath.exists():
        return

    with open(fpath, "rb") as video:
        now = datetime.now()
        current_time = now.strftime("%H:%M:%S")
        bot.send_message(CHAT_ID, f"Motion Detected ({alert_label}) {current_time}")
        bot.send_video(CHAT_ID, video, supports_streaming=True)




