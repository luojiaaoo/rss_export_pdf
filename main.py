import platform
from DrissionPage import Chromium, ChromiumOptions
import os
import atexit
import tomllib
import asyncio
from rss_parser import RSSParser
import httpx
from loguru import logger
from dateutil import parser as date_parser
from pathvalidate import sanitize_filename
from customize import customize_callout
import shutil
from tenacity import (
    retry,
    stop_after_attempt,
    stop_after_delay,
    wait_random,
    before_log,
    after_log,
    before_sleep_log,
)
import sys as _sys

logger.remove()
logger.add(_sys.stderr, level="DEBUG")

# 浏览器准备
co = (
    ChromiumOptions()
    .set_user_data_path("./browser_user_data")
    .mute(True)
    .no_imgs(False)
)


if platform.system() == "Linux":
    co.set_argument("--headless=new")
    co.set_argument("--no-sandbox")
    co.set_browser_path(shutil.which("chromium-browser"))
    co.set_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
    )
elif platform.system() == "Windows":
    co.set_argument("--start-maximized")

browser = Chromium(addr_or_opts=co)
atexit.register(lambda: browser.quit(del_data=True))
save_path = "output"

# 获取rss订阅列表
with open("config.toml", mode="rb") as toml_f:
    conf = tomllib.load(toml_f)


@retry(
    stop=stop_after_attempt(3) | stop_after_delay(60),
    wait=wait_random(min=1, max=2),
    before=before_log(logger, "DEBUG"),
    after=after_log(logger, "DEBUG"),
    before_sleep=before_sleep_log(logger, "DEBUG"),
)
def save_as_pdf(save_filepath, link):
    logger.info(f"发起保存为PDF的任务; URL:{link}; 保存路径:{save_filepath}")
    _tab = browser.new_tab()
    _tab.get(link)
    try:
        _tab.save(path=save_filepath, as_pdf=True)
        logger.info(f"保存URL{link}为PDF; 保存路径:{save_filepath}")
    finally:
        _tab.close()


async def async_save_as_pdf(save_filepath, link, semaphore):
    async with semaphore:
        await asyncio.to_thread(save_as_pdf, save_filepath, link)
        await customize_callout(save_filepath, link)


async def export_pdf_from_rss(rss_url, semaphore):
    async with httpx.AsyncClient() as client:
        all_article = []
        response = await client.get(rss_url)
        rss = RSSParser.parse(response.text)
        lang = rss.channel.language.content
        rss_channel_name = rss.channel.title.content
        version = rss.version.content
        logger.info(
            f"获取:{rss_channel_name}({rss_url}); 语言:{lang}; RSS版本:{version}"
        )
        for item in rss.channel.items:
            title = item.title.content
            description = item.description.content
            links = [i.content for i in item.links]
            time_create = date_parser.parser().parse(str(item.pub_date.content))
            date_create = f"{time_create:%Y%m%d%H%M%S}"
            all_article.extend(
                [
                    (
                        f"{title}" + ("-{i}" if i != 0 else ""),
                        link,
                        date_create,
                        description,
                    )
                    for i, link in enumerate(links)
                ]
            )
        tasks = []
        for title, link, date_create, description in all_article:
            save_filepath = os.path.join(
                save_path,
                (
                    sanitize_filename(
                        date_create + "_" + rss_channel_name + "_" + title
                    )
                    + ".pdf"
                ),
            )
            if not os.path.exists(save_filepath):
                tasks.append(
                    asyncio.create_task(
                        async_save_as_pdf(save_filepath, link, semaphore)
                    )
                )
        return tasks


parallal = int(os.environ.get("parallal", 10))
logger.info(f"并发数为：{parallal}")


async def main():
    tasks = []
    semaphore = asyncio.Semaphore(parallal)
    for rss_abbr in conf.keys():
        rss_url = conf[rss_abbr]["rss_url"]
        tasks.extend(await export_pdf_from_rss(rss_url, semaphore))
    await asyncio.gather(*tasks)


asyncio.run(main())
