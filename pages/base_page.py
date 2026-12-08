"""Reusable BasePage encapsulating explicit waits and resilient Selenium interactions."""

from __future__ import annotations

from typing import List, Optional, Tuple

from selenium.common.exceptions import (
    ElementClickInterceptedException,
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from utils.config import get_config
from utils.logger import get_logger
from utils.url_validator import validate_target_url

Locator = Tuple[str, str]


class BasePage:
    """Base Page Object providing shared browser interaction and wait primitives."""

    def __init__(self, driver: WebDriver, timeout: Optional[int] = None) -> None:
        self.driver = driver
        self.timeout = timeout or get_config().browser.explicit_timeout
        self.wait = WebDriverWait(
            self.driver,
            self.timeout,
            ignored_exceptions=(StaleElementReferenceException,),
        )
        self.logger = get_logger(self.__class__.__name__)

    def navigate(self, url: str) -> None:
        """Validate target URL and navigate the browser to it."""
        safe_url = validate_target_url(url)
        self.logger.info("Navigating to %s", safe_url)
        self.driver.get(safe_url)

    def get_current_url(self) -> str:
        """Return the active browser URL."""
        return self.driver.current_url

    def get_title(self) -> str:
        """Return the current page document title."""
        return self.driver.title

    def find_visible(self, locator: Locator, timeout: Optional[int] = None) -> WebElement:
        """Wait until an element is present and visible, then return it."""
        wait = self._custom_wait(timeout)
        return wait.until(EC.visibility_of_element_located(locator))

    def find_present(self, locator: Locator, timeout: Optional[int] = None) -> WebElement:
        """Wait until an element is present in the DOM."""
        wait = self._custom_wait(timeout)
        return wait.until(EC.presence_of_element_located(locator))

    def find_all_present(
        self, locator: Locator, timeout: Optional[int] = None
    ) -> List[WebElement]:
        """Wait until at least one matching element is present in the DOM."""
        wait = self._custom_wait(timeout)
        return wait.until(EC.presence_of_all_elements_located(locator))

    def find_all_immediate(self, locator: Locator) -> List[WebElement]:
        """Return matching elements immediately without waiting (useful for zero-count checks)."""
        return self.driver.find_elements(*locator)

    def click(self, locator: Locator, timeout: Optional[int] = None) -> None:
        """Wait until element is clickable and perform a click with stale/intercept recovery."""
        wait = self._custom_wait(timeout)
        for attempt in range(2):
            element = wait.until(EC.element_to_be_clickable(locator))
            try:
                element.click()
                return
            except StaleElementReferenceException:
                if attempt == 1:
                    raise
                self.logger.warning("Stale element on click %s; retrying.", locator)
            except ElementClickInterceptedException:
                self.logger.warning(
                    "Click intercepted on %s; scrolling into view and retrying.", locator
                )
                self.driver.execute_script(
                    "arguments[0].scrollIntoView({block: 'center'});", element
                )
                element.click()
                return

    def type_text(
        self,
        locator: Locator,
        text: str,
        clear_first: bool = True,
        timeout: Optional[int] = None,
    ) -> None:
        """Wait for visible input element, optionally clear it, and send keys."""
        element = self.find_visible(locator, timeout=timeout)
        if clear_first:
            element.clear()
        element.send_keys(text)

    def submit_form(self, locator: Locator, timeout: Optional[int] = None) -> None:
        """Submit a form via the located element."""
        element = self.find_visible(locator, timeout=timeout)
        element.submit()

    def get_text(self, locator: Locator, timeout: Optional[int] = None) -> str:
        """Return trimmed visible text for the located element."""
        return self.find_visible(locator, timeout=timeout).text.strip()

    def get_attribute(
        self, locator: Locator, attribute: str, timeout: Optional[int] = None
    ) -> Optional[str]:
        """Return an attribute value for the located element."""
        return self.find_present(locator, timeout=timeout).get_attribute(attribute)

    def select_by_value(
        self, locator: Locator, value: str, timeout: Optional[int] = None
    ) -> None:
        """Select a dropdown option by its value attribute."""
        element = self.find_visible(locator, timeout=timeout)
        Select(element).select_by_value(value)

    def is_visible(self, locator: Locator, timeout: int = 2) -> bool:
        """Return True if the element becomes visible within the given timeout."""
        try:
            self.find_visible(locator, timeout=timeout)
            return True
        except (TimeoutException, NoSuchElementException):
            return False

    def is_present(self, locator: Locator) -> bool:
        """Return True if at least one matching element exists in the DOM."""
        return len(self.driver.find_elements(*locator)) > 0

    def wait_for_url_contains(self, fragment: str, timeout: Optional[int] = None) -> bool:
        """Wait until the current URL contains the specified substring."""
        wait = self._custom_wait(timeout)
        return bool(wait.until(EC.url_contains(fragment)))

    def execute_script(self, script: str, *args: object) -> object:
        """Execute JavaScript in the current browser context."""
        try:
            return self.driver.execute_script(script, *args)
        except WebDriverException as exc:
            self.logger.error("JavaScript execution failed: %s", exc)
            raise

    def _custom_wait(self, timeout: Optional[int]) -> WebDriverWait:
        if timeout is None or timeout == self.timeout:
            return self.wait
        return WebDriverWait(
            self.driver,
            timeout,
            ignored_exceptions=(StaleElementReferenceException,),
        )
