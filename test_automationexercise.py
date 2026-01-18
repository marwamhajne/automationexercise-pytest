import os
import time
import pytest

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

BASE_URL = "https://automationexercise.com/"


class TestAutomationExercise:

    @pytest.fixture(scope="function")
    def driver(self):
        options = webdriver.ChromeOptions()
        options.add_argument("--start-maximized")
        options.add_argument("--incognito")
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        yield driver
        driver.quit()

    def wait_visible(self, driver, locator, timeout=15):
        return WebDriverWait(driver, timeout).until(
            EC.visibility_of_element_located(locator)
        )

    def wait_clickable(self, driver, locator, timeout=15):
        return WebDriverWait(driver, timeout).until(
            EC.element_to_be_clickable(locator)
        )

    def close_ad_if_present(self, driver):
        try:
            WebDriverWait(driver, 2).until(
                EC.element_to_be_clickable((
                    By.XPATH,
                    "//button[normalize-space()='Close' or normalize-space()='×' or normalize-space()='X' "
                    "or contains(@id,'dismiss') or contains(@aria-label,'Close') or contains(@title,'Close')]"
                ))
            ).click()
            time.sleep(1)
            return
        except Exception:
            pass

        try:
            WebDriverWait(driver, 2).until(
                EC.element_to_be_clickable((
                    By.XPATH,
                    "//*[normalize-space()='×' or normalize-space()='X' or @aria-label='Close' "
                    "or @title='Close' or contains(@id,'dismiss')]"
                ))
            ).click()
            time.sleep(1)
            return
        except Exception:
            pass

        try:
            frames = driver.find_elements(By.TAG_NAME, "iframe")
        except Exception:
            frames = []

        for i in range(len(frames)):
            try:
                driver.switch_to.default_content()
            except Exception:
                pass

            try:
                frames = driver.find_elements(By.TAG_NAME, "iframe")
                driver.switch_to.frame(frames[i])

                try:
                    WebDriverWait(driver, 1).until(
                        EC.element_to_be_clickable((
                            By.XPATH,
                            "//button[normalize-space()='Close' or normalize-space()='×' or normalize-space()='X' "
                            "or contains(@id,'dismiss') or contains(@aria-label,'Close') or contains(@title,'Close')]"
                        ))
                    ).click()
                    time.sleep(1)
                    break
                except Exception:
                    pass

                try:
                    WebDriverWait(driver, 1).until(
                        EC.element_to_be_clickable((
                            By.XPATH,
                            "//*[normalize-space()='×' or normalize-space()='X' or @aria-label='Close' "
                            "or @title='Close' or contains(@id,'dismiss')]"
                        ))
                    ).click()
                    time.sleep(1)
                    break
                except Exception:
                    pass

            except Exception:
                pass

        try:
            driver.switch_to.default_content()
        except Exception:
            pass

    def open_home(self, driver):
        driver.get(BASE_URL)
        self.close_ad_if_present(driver)

        try:
            WebDriverWait(driver, 3).until(
                EC.element_to_be_clickable(
                    (By.XPATH, "//button[contains(.,'Consent') or contains(.,'I Agree') or contains(.,'OK')]")
                )
            ).click()
        except Exception:
            pass

    def login(self, driver, email, password):
        self.open_home(driver)
        self.wait_clickable(driver, (By.LINK_TEXT, "Signup / Login")).click()
        self.close_ad_if_present(driver)

        email_input = self.wait_visible(driver, (By.XPATH, "//input[@data-qa='login-email']"))
        pass_input = self.wait_visible(driver, (By.XPATH, "//input[@data-qa='login-password']"))
        login_btn = self.wait_clickable(driver, (By.XPATH, "//button[@data-qa='login-button']"))

        email_input.clear()
        email_input.send_keys(email)
        pass_input.clear()
        pass_input.send_keys(password)
        login_btn.click()

    def test_verify_test_cases_page(self, driver):
        """
        Test to verify the Test Cases page.

        Steps:
        1. Open the home page
        2. Click on the "Test Cases" link
        3. Verify that the Test Cases page is displayed

        Expected Results:
        - The Test Cases page opens successfully
        """
        self.open_home(driver)
        self.wait_clickable(driver, (By.XPATH, "//a[contains(@href,'/test_cases')]")).click()
        self.close_ad_if_present(driver)

        heading = self.wait_visible(
            driver,
            (By.XPATH, "//*[contains(translate(.,'abcdefghijklmnopqrstuvwxyz','ABCDEFGHIJKLMNOPQRSTUVWXYZ'),'TEST CASES')]")
        )
        assert heading.is_displayed()

    def test_verify_subscription_home_page(self, driver):
        """
        Test to verify subscription functionality on the home page.

        Steps:
        1. Open the home page
        2. Scroll to the subscription section
        3. Enter an email and click Subscribe
        4. Verify the success message is displayed

        Expected Results:
        - Subscription success message appears
        """
        self.open_home(driver)
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(1)
        self.close_ad_if_present(driver)

        email_box = self.wait_visible(driver, (By.ID, "susbscribe_email"))
        email_box.clear()
        email_box.send_keys(f"student_{int(time.time())}@example.com")

        self.wait_clickable(driver, (By.ID, "subscribe")).click()

        success_msg = self.wait_visible(
            driver,
            (By.XPATH, "//*[contains(., 'successfully subscribed')]")
        )
        assert success_msg.is_displayed()

    def test_search_product(self, driver):
        """
        Test to verify product search functionality.

        Steps:
        1. Open the Products page
        2. Enter a product name in the search field
        3. Click the search button
        4. Verify products are displayed

        Expected Results:
        - Matching products appear in the results
        """
        driver.get("https://automationexercise.com/products")
        self.close_ad_if_present(driver)
        time.sleep(1)

        search_input = self.wait_visible(driver, (By.ID, "search_product"))
        driver.execute_script("arguments[0].scrollIntoView(true);", search_input)
        time.sleep(1)
        self.close_ad_if_present(driver)

        search_input.clear()
        search_input.send_keys("Dress")
        self.wait_clickable(driver, (By.ID, "submit_search")).click()

        results = WebDriverWait(driver, 25).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, ".product-image-wrapper"))
        )
        assert len(results) > 0

    @pytest.mark.parametrize(
        "bad_email,bad_password",
        [
            ("wrong1@example.com", "123456"),
            ("wrong2@example.com", "password"),
            ("not_an_email@example.com", "abcdef"),
        ],
    )
    def test_login_user_incorrect_email_and_password(self, driver, bad_email, bad_password):
        """
        Test to verify login with incorrect credentials.

        Steps:
        1. Open login page
        2. Enter invalid email and password
        3. Click Login
        4. Verify error message

        Expected Results:
        - Error message is displayed
        """
        self.open_home(driver)
        self.wait_clickable(driver, (By.LINK_TEXT, "Signup / Login")).click()
        self.close_ad_if_present(driver)

        email_input = self.wait_visible(driver, (By.XPATH, "//input[@data-qa='login-email']"))
        pass_input = self.wait_visible(driver, (By.XPATH, "//input[@data-qa='login-password']"))
        login_btn = self.wait_clickable(driver, (By.XPATH, "//button[@data-qa='login-button']"))

        email_input.send_keys(bad_email)
        pass_input.send_keys(bad_password)
        login_btn.click()

        error_msg = self.wait_visible(
            driver,
            (By.XPATH, "//*[contains(text(),'Your email or password is incorrect!')]")
        )
        assert error_msg.is_displayed()

    def test_logout_user(self, driver):
        """
        Test to verify logout functionality.

        Steps:
        1. Login with valid credentials
        2. Click Logout
        3. Verify login page appears

        Expected Results:
        - User is logged out successfully
        """
        email = os.getenv("AE_EMAIL", "")
        password = os.getenv("AE_PASSWORD", "")

        if not (email and password):
            pytest.skip("AE_EMAIL / AE_PASSWORD not set")

        self.login(driver, email, password)
        self.wait_clickable(driver, (By.LINK_TEXT, "Logout")).click()
        self.close_ad_if_present(driver)

        login_title = self.wait_visible(
            driver,
            (By.XPATH, "//h2[contains(text(),'Login to your account')]")
        )
        assert login_title.is_displayed()
