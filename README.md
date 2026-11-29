# Swag Labs – Unit 1 lab: BDD Automation Design and Framework Practices

behave (Cucumber for Python) + Selenium WebDriver · Application under test: https://www.saucedemo.com (Swag Labs)

Plain BDD Cucumber project: Gherkin features, step definitions, hooks, Page Objects and `behave.ini`; everything runs with the `behave` command.

This lab is the code of [ATEST03-unit1](https://github.com/TrangTT4T/ATEST03-unit1) moved from the Shopify demo store (sauce-demo.myshopify.com) to Swag Labs. The Shopify store's Cloudflare check ("Verify you are human", "Just a moment...") and rate limit stopped the browser tests on some networks, and a bot check is never bypassed; Swag Labs is a demo shop made for test automation, with `data-test` attributes on its elements and the demo accounts listed on its login page.

```text
unit1-lab/
├── behave.ini                  # paths = TestSuites, reports, default tags (not @known_defect), -D env / account
├── config/ENV_CONFIG.json      # environments: base_url, browser, headless, timeout, window size (behave -D env=local)
├── requirements.txt
├── .env.example                # the demo account variables; copy to .env (git ignores .env: never pushed)
├── Inputs/products.json        # test data: the 6 products (id, price, description)
├── Pages/                      # Page Objects, one class per file, locators at the bottom of the class
│   ├── Login/                  # login_page
│   ├── Inventory/              # inventory_page (products list), product_page
│   ├── Cart/                   # cart_page
│   ├── Checkout/               # checkout_information / overview / complete
│   ├── CommonPages/            # header (title, cart badge, cart icon), side_menu (logout, reset app state)
│   └── shop.py                 # Shop: every page object of one scenario = context.shop
├── selenium_wrapper/
│   ├── base_page.py            # BasePage: open, find, click, type, waits, checks (open_page has @retry)
│   ├── element_finder.py       # ElementFinder: locator string -> (By, criteria)
│   ├── driver_factory.py       # DriverFactory: Chrome/Firefox, password manager off, CHROMEDRIVER_PATH
│   └── env_config.py           # EnvConfig: reads config/ENV_CONFIG.json
├── utilities/
│   ├── Setting/                # CredentialsManager: demo accounts from .env
│   ├── TestDataUtil/           # TestData: Inputs/ files, made-up logins and customers (Faker)
│   ├── LoginStrategy/          # LoginStrategy: log in once, then reuse the cookie
│   ├── Assertions/             # SoftAssert: every wrong value of a step in one failure
│   ├── Decorators/             # @retry
│   ├── Exceptions/             # FrameworkError, ConfigError, TestDataError, LoginStateError
│   ├── enum/                   # Account, SortOption
│   ├── converters/             # MoneyConverter: "$29.99" -> 29.99
│   └── Reporting/              # html_report (readable HTML), allure_environment (environment.properties)
├── TestSuites/                 # everything behave runs
│   ├── features/               # Gherkin specs: login, product, cart, checkout
│   ├── steps/                  # step definitions, one file per area, on context.shop
│   └── environment.py          # hooks: settings, browser per scenario, context.shop, screenshot on failure
└── reports/                    # generated reports (not committed)
```

| Feature | Requirement tag | Risk | Scenarios |
| --- | --- | --- | --- |
| `login.feature` | `@secure_login` | High | log in, 5 rejected logins (unknown user, wrong password, locked-out user, missing username, missing password), log out |
| `product.feature` | `@browse_catalog`, `@product_details` | High (sorting Medium) | the 6 products with description and price, 4 sort orders, product page |
| `cart.feature` | `@add_to_cart`, `@update_cart` | Critical | add one, add several, add from the product page, remove in the cart, remove on the products page |
| `checkout.feature` | `@checkout` | Critical | complete an order, item total / tax / total, 3 required fields |

## Run

Requires **Python 3.12**: the version in `.python-version`.

```bash
pip install -r requirements.txt
cp .env.example .env                # fill in the demo accounts shown on https://www.saucedemo.com
behave --dry-run                    # every step implemented
behave                              # run all + write report: 30 scenarios
behave -D headless=false            # run all with browser + write report
behave --tags=@smoke                # smoke only: log in, add to cart, complete an order
behave --tags=@checkout             # every scenario of feature checkout
behave --tags=@known_defect         # finding F1 only (fails until Swag Labs fixes it)
behave -D account=problem-user      # the same scenarios as another demo account (see below)
behave -D env=local                 # another environment of config/ENV_CONFIG.json
behave -f allure_behave.formatter:AllureFormatter -o reports/allure-results -f progress     # Allure results, default is report html
```

Without `.env`, every scenario is skipped and the run says which variables to set. No account is written in a file that goes to GitHub: the demo accounts come from `.env`, the wrong logins and the checkout customer are made up by Faker for every run.

## Framework

* **Settings** come from `config/ENV_CONFIG.json`: `behave -D env=local` picks another environment (default: the file's `default`), and `-D base_url=… / browser=… / headless=… / timeout=…` or the variables `BASE_URL`, `BROWSER`, `HEADLESS`, `ENV` override one value for a run. A wrong name stops the run with `ConfigError` and the valid names.
* **Page objects per scenario:** `before_scenario` opens a new browser and builds `context.shop` (`Shop`): steps write `context.shop.cart.get_product_names()`, `context.shop.header.open_cart()`, `context.shop.menu.logout()`. The header and the side menu are shared by every page, so they are their own classes in `Pages/CommonPages/`.
* **Log in once, then the cookie:** `Given the customer is logged in` goes through `LoginStrategy`. The first scenario logs in through the form and keeps the browser's cookies; the next scenarios add them to their new browser and open the products page directly (renewed after 9 minutes, because Swag Labs' cookie lasts 10). The cart is still empty in every scenario: it lives in the browser's localStorage, which a new browser does not have. The login scenarios themselves always use the form. The end of the run logs `Logins: 1 through the form, 23 from a saved cookie`.
* **Test data:** products in `Inputs/products.json` (`TestData.product()` fails with `TestDataError` for an unknown name); accounts from `.env` (`CredentialsManager`); wrong logins and checkout customers made up by Faker. A typo in a sort option fails with the valid labels (`SortOption`).
* **SoftAssert** in the steps that check several values (product card, product page): every wrong value shows in one failure instead of stopping at the first.
* **@retry** on `open_page`: a page load that timed out is tried once more; assertions are never retried.
* **Allure:** every run writes `reports/allure-results/environment.properties` (environment, base URL, browser, headless, account, Python), shown as "Environment" in the Allure report.

## Other demo accounts

Swag Labs has six demo accounts; four of them have defects on purpose, for practice. `behave -D account=<name>` (or `account` in `behave.ini`) makes `Given the customer is logged in` and the login smoke scenario use that account; its username goes in `.env` (see `.env.example`). The other login scenarios always use the standard and the locked-out accounts.

Run on 2026-11-27 (30 scenarios each):

| Account (`-D account=`) | Result | What the failing scenarios show |
| --- | --- | --- |
| `standard-user` (default) | 30 passed | — |
| `performance-glitch-user` | 30 passed | the login takes several seconds; the explicit waits absorb it |
| `visual-user` | 22 passed, 6 failed, 2 errors | the products page shows wrong prices (e.g. Bike Light not $9.99), so price sorting is wrong too; cart and checkout totals stay right |
| `error-user` | 22 passed, 1 failed, 7 errors | sorting opens an alert "Sorting is broken! This error has been reported to Backtrace."; only some products can be added; Remove on the products page does nothing; the product page has no description; the last name field takes no text yet the form goes on; Finish does not complete the order |
| `problem-user` | 18 passed, 8 failed, 4 errors | sorting does nothing; a product name opens the wrong product page ("ITEM NOT FOUND"); some products cannot be added (from the list or the product page); Remove on the products page does nothing; typing the last name overwrites the first name, so checkout never passes the information form |

An "error" is a step that ended in an exception (a timeout, an unexpected alert) rather than a failed assertion; behave counts it apart and the run still saves its screenshot.

**Chrome's password manager is switched off** in `selenium_wrapper/driver_factory.py`: after a login with the demo password, Chrome may open its "password found in a data breach" dialog, which silently swallows the next clicks (Logout, Continue …). Playwright's browsers have it off already.

## Known defect

**F1 — Reset App State leaves the buttons as "Remove":** after Reset App State (side menu) the cart is empty, but the product's button still says "Remove". The scenario `Reset App State empties the cart and resets the buttons` states the expected behaviour and is tagged `@known_defect`, which `behave.ini` excludes by default; `behave --tags=@known_defect` shows it failing.
