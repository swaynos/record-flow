"""Create the recorder's dedicated, site-independent Chrome session."""

from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.webdriver import WebDriver


def create_driver():
    """Use Selenium's temporary profile, never a personal Chrome profile."""
    options = Options()
    options.add_argument("--disable-background-timer-throttling")
    driver = WebDriver(options=options)
    try:
        driver.set_window_size(1280, 900)
        driver.get("about:blank")
    except Exception:
        driver.quit()
        raise
    return driver
