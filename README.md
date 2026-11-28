# Swag Labs – Unit 1 lab: BDD Automation Design and Framework Practices

behave (Cucumber for Python) + Selenium WebDriver · Application under test: https://www.saucedemo.com (Swag Labs)

Plain BDD Cucumber project: Gherkin features, step definitions, hooks, Page Objects and `behave.ini`; everything runs with the `behave` command.

This lab is the code of [ATEST03-unit1](https://github.com/TrangTT4T/ATEST03-unit1) moved from the Shopify demo store (sauce-demo.myshopify.com) to Swag Labs. The Shopify store's Cloudflare check ("Verify you are human", "Just a moment...") and rate limit stopped the browser tests on some networks, and a bot check is never bypassed; Swag Labs is a demo shop made for test automation, with `data-test` attributes on its elements and the demo accounts listed on its login page.

```text
unit1-lab/
├── behave.ini                  # userdata (base_url, browser), reports, default tags (not @known_defect)
├── requirements.txt
├── .env.example                # the demo account variables; copy to .env (git ignores .env: never pushed)
├── pages/                      # Selenium Page Objects: login, inventory (products), product, cart, 3 checkout pages
├── tests/                      # everything behave runs
│   ├── features/               # Gherkin specs: login, product, cart, checkout
│   ├── steps/                  # step definitions, one file per area
│   └── environment.py          # hooks: browser per scenario, accounts from .env, screenshot on failure
├── dataset/products.json       # test data: the 6 products (id, price, description)
├── helper_utility/
│   ├── helpers.py              # Helper: by_locator(), products, accounts, made-up data (Faker)
│   └── pdf_receipt.py          # PdfReceipt: the downloaded order PDF read into fields (pypdf)
├── html_report.py              # readable HTML report
└── reports/                    # generated report (not committed)
```

| Feature | Requirement tag | Risk | Scenarios |
| --- | --- | --- | --- |
| `login.feature` | `@secure_login` | High | log in, 5 rejected logins (unknown user, wrong password, locked-out user, missing username, missing password), log out |
| `product.feature` | `@browse_catalog`, `@product_details` | High (sorting Medium) | the 6 products with description and price, 4 sort orders, product page |
| `cart.feature` | `@add_to_cart`, `@update_cart` | Critical | add one, add several, add from the product page, remove in the cart, remove on the products page |
| `checkout.feature` | `@checkout` | Critical | complete an order, item total / tax / total, 3 required fields, the PDF receipt matches the order |

## Run

Requires **Python 3.12**: the version in `.python-version`.

```bash
pip install -r requirements.txt
cp .env.example .env                # fill in the demo accounts shown on https://www.saucedemo.com
behave --dry-run                    # every step implemented
behave                              # run all + write report: 32 scenarios
behave -D headless=false            # run all with browser + write report
behave --tags=@smoke                # smoke only: log in, add to cart, complete an order
behave --tags=@checkout             # every scenario of feature checkout
behave --tags=@known_defect         # finding F1 only (fails until Swag Labs fixes it)
behave -D account=problem-user      # the same scenarios as another demo account (see below)
behave -f allure_behave.formatter:AllureFormatter -o reports/allure-results -f progress     # Allure results, default is report html
```

Without `.env`, every scenario is skipped and the run says which variables to set. No account is written in a file that goes to GitHub: the demo accounts come from `.env`, the wrong logins and the checkout customer are made up by Faker for every run.

## PDF receipt

The order-complete page has a **Generate PDF order** button. Chrome saves the download in an empty folder per scenario (`download.default_directory`, set in `tests/environment.py`); `CheckoutCompletePage.download_pdf_order()` clicks and waits until the PDF is fully written. `PdfReceipt` (`helper_utility/pdf_receipt.py`, pypdf) reads it into fields, and the scenario `The PDF receipt matches the order` compares them with the order: file name, one page, title, today's date, the customer's name and postal code, every product with its price from `products.json`, the item total, tax and total. The PDF's text is letter-spaced in places ("T ax", "T -Shirt"), so labels and names are compared without spaces.

## Other demo accounts

Swag Labs has six demo accounts; four of them have defects on purpose, for practice. `behave -D account=<name>` (or `account` in `behave.ini`) makes `Given the customer is logged in` and the login smoke scenario use that account; its username goes in `.env` (see `.env.example`). The other login scenarios always use the standard and the locked-out accounts.

Run on 2026-11-27, before the 2 PDF scenarios were added (30 scenarios each):

| Account (`-D account=`) | Result | What the failing scenarios show |
| --- | --- | --- |
| `standard-user` (default) | 30 passed | — |
| `performance-glitch-user` | 30 passed | the login takes several seconds; the explicit waits absorb it |
| `visual-user` | 22 passed, 6 failed, 2 errors | the products page shows wrong prices (e.g. Bike Light not $9.99), so price sorting is wrong too; cart and checkout totals stay right |
| `error-user` | 22 passed, 1 failed, 7 errors | sorting opens an alert "Sorting is broken! This error has been reported to Backtrace."; only some products can be added; Remove on the products page does nothing; the product page has no description; the last name field takes no text yet the form goes on; Finish does not complete the order |
| `problem-user` | 18 passed, 8 failed, 4 errors | sorting does nothing; a product name opens the wrong product page ("ITEM NOT FOUND"); some products cannot be added (from the list or the product page); Remove on the products page does nothing; typing the last name overwrites the first name, so checkout never passes the information form |

An "error" is a step that ended in an exception (a timeout, an unexpected alert) rather than a failed assertion; behave counts it apart and the run still saves its screenshot.

**Chrome's password manager is switched off** in `tests/environment.py`: after a login with the demo password, Chrome may open its "password found in a data breach" dialog, which silently swallows the next clicks (Logout, Continue …). Playwright's browsers have it off already.

## Known defect

**F1 — Reset App State leaves the buttons as "Remove":** after Reset App State (side menu) the cart is empty, but the product's button still says "Remove". The scenario `Reset App State empties the cart and resets the buttons` states the expected behaviour and is tagged `@known_defect`, which `behave.ini` excludes by default; `behave --tags=@known_defect` shows it failing.
