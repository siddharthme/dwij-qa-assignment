# Dwij AI – QA Automation Assignment

Python solution for both parts of the practical assignment:

- **Part 1 – UI automation** of [Sauce Demo](https://www.saucedemo.com) with **Playwright** and **pytest**, using Page Objects.
- **Part 2 – Data comparison**: `compare_records(expected, actual, key)` with a CSV loader, a report formatter and unit tests.

Requires **Python 3.10+**. All commands are run from the repository root.

## Quick start

### Part 1 – UI tests

```bash
pip install -r requirements.txt
python -m playwright install chromium
python -m pytest ui_automation
```

### Part 2 – Data comparison

```bash
pip install -r requirements.txt          # skip if already done for Part 1
python -m data_compare.run_compare        # prints the report for the sample CSVs
python -m pytest data_compare             # unit tests for the comparison rules
```

`python -m pytest` on its own runs both parts.

### Configuration (environment variables)

Nothing environment-specific is written inside the tests. Defaults live in `ui_automation/config/settings.py` and can be overridden:

| Variable | Default | Purpose |
|---|---|---|
| `BASE_URL` | `https://www.saucedemo.com` | Site under test |
| `BROWSER` | `chromium` | `chromium`, `firefox` or `webkit` (install it first with `python -m playwright install <name>`) |
| `HEADLESS` | `true` | Set to `false` to watch the browser |
| `TIMEOUT_MS` | `10000` | Default wait for actions and assertions |
| `SLOW_USER_TIMEOUT_MS` | `20000` | Longer wait used only for `performance_glitch_user` |
| `SAUCE_PASSWORD` | `secret_sauce` | Public practice password shown on the Sauce Demo login page |

Example: `BROWSER=firefox HEADLESS=false python -m pytest ui_automation` (in PowerShell: `$env:BROWSER="firefox"; python -m pytest ui_automation`).

To show the slow-user test passes repeatedly: `python -m pytest ui_automation/tests/test_performance_user.py --count 10` (uses `pytest-repeat`).

When a UI test fails, the error message explains what was expected and a full-page screenshot is saved to `artifacts/screenshots/<test name>.png`. The path is printed in the failure output.

## Folder structure

```
.
├── ui_automation/                 # Part 1
│   ├── config/settings.py         # base URL, browser, timeouts, password from env vars
│   ├── pages/                     # Page Objects: one class per screen
│   │   ├── base_page.py           #   shared header (cart link and badge), open()
│   │   ├── login_page.py
│   │   ├── inventory_page.py      #   product list, sorting, add to cart
│   │   ├── cart_page.py
│   │   └── checkout_pages.py      #   your info, overview (totals), complete
│   ├── data/
│   │   ├── login_cases.json       # data for the data-driven login test
│   │   ├── loader.py              # turns the JSON into LoginCase objects
│   │   └── checkout.py            # customer details for checkout
│   ├── utils/money.py             # "$29.99" -> Decimal("29.99")
│   └── tests/
│       ├── conftest.py            # browser/page fixtures, screenshot on failure
│       ├── test_money.py          # unit tests for utils/money.py (no browser)
│       ├── test_login.py          # scenario 1
│       ├── test_sorting.py        # scenario 2
│       ├── test_checkout.py       # scenario 3
│       └── test_performance_user.py  # scenario 4
├── data_compare/                  # Part 2
│   ├── compare.py                 # compare_records(), format_report()
│   ├── loader.py                  # load_csv()
│   ├── run_compare.py             # runs the comparison on the sample data
│   ├── data/expected.csv, actual.csv
│   └── tests/test_compare.py, test_loader.py
├── pytest.ini
└── requirements.txt
```

**Why this layout:**

- The two parts are separate packages because they are unrelated: Part 2 has no browser code.
- Within Part 1, each layer changes for one reason only:
  - **pages:** how a screen looks.
  - **data:** which inputs are used.
  - **config:** where and how the tests run.
  - **tests:** what behaviour is checked.
- If a screen changes, only its page object needs editing. The tests read like the scenarios in the brief.

## Part 1 – Design notes

### Locator strategy

I locate elements by Sauce Demo's `data-test` attributes through Playwright's `get_by_test_id()`. In `conftest.py` it is configured with `set_test_id_attribute("data-test")`. These attributes exist for testing, so they don't change when styling, layout or wording changes.

For the "Add to cart" button, I find it by role and visible name inside a product card (`item.get_by_role("button", name="Add to cart")`). This makes the code independent of the product-specific test IDs. I avoid CSS classes, XPath and positions in long paths.

### Wait strategy

There are no fixed sleeps anywhere (`time.sleep` / `wait_for_timeout` are not used). Every wait is tied to a condition:

- **Actions:** Playwright actions (`click`, `fill`, `select_option`) wait until the element is ready.
- **Checks:** assertions use Playwright's web-first `expect(...)`, which retries until the condition is true or the timeout ends. Examples: the URL is `/inventory.html`, the badge shows `2`, the button changed to "Remove".
- **Screen loaded:** each page object has an `expect_loaded()` that waits for its screen before the test reads data from it.
- **Slow user:** `performance_glitch_user` takes about 5 seconds to show the product list. The test waits for the product list to appear, with a longer limit from `SLOW_USER_TIMEOUT_MS`. It passes as soon as the list appears and fails only if the list never appears within the limit.

### Test independence

The browser is shared, but each test gets a new browser context: separate cookies and local storage, where Sauce Demo keeps the cart. Each test logs in through a fixture, so tests can run alone or in any order.

### What each test checks

1. **Login (data-driven):** one test, with 3 cases loaded from `ui_automation/data/login_cases.json`.
   - The successful case checks that the user reached the product list and no error is shown.
   - The two failing cases check the exact error text, and that the user is still on the login screen.
2. **Sorting:** chooses "Price (low to high)", reads all prices from the page, and checks the list equals the original prices in sorted order, so a product lost or repeated by sorting is also caught. There are no hard-coded prices. It also checks that there are at least 2 prices, so an empty page can't pass.
3. **Checkout totals:**
   - Adds the first two products, remembering their names and prices.
   - Checks the cart badge shows 2, then checks out with test customer details.
   - On the overview page, checks that:
     - The listed products are the ones added.
     - Item total = sum of the two prices.
     - Total = item total + the tax shown.
   - Finishes the order and checks the confirmation message.
   - Money is handled as `Decimal`, so cents add up exactly.
4. **Slow user:** logs in as `performance_glitch_user` and confirms the product list loads and is not empty, with no sleep.

## Part 2 – Data comparison

`compare_records(expected, actual, key)` returns a `ComparisonResult` with three fields:

- `missing`: keys in `expected` but not in `actual`
- `unexpected`: keys in `actual` but not in `expected`
- `mismatched`: a list of `FieldMismatch(key, field, expected, actual)`, one per differing field

How the rules are applied:

- **Row order:** rows are indexed by key in a dictionary, so order never matters.
- **Text:** leading and trailing spaces are removed and case is ignored (`casefold()`).
- **Numbers:** a value that parses as a number is compared as a `Decimal`, so `1500` equals `1500.00`, and `2200.5` equals `2200.50`.
- **Duplicate keys:** a duplicate in either input raises `DuplicateKeyError`, with the key and input named in the message, e.g. `Duplicate policy_id 'P2' in expected`.
- **No printing:** `compare_records` never prints. `format_report()` turns the result into text, and `run_compare.py` prints it.

### Result for the sample data

Output of `python -m data_compare.run_compare`:

```
Missing (in expected, not in actual): P1004
Unexpected (in actual, not in expected): P1006
Mismatched fields:
  P1003 premium: expected '980.00', actual '890.00'
  P1005 status: expected 'Active', actual 'Cancelled'
```

Why each row is or isn't a difference:

| policy_id | Result | Reason |
|---|---|---|
| P1001 | No difference | `1500.00` vs `1500` are the same number; `Active` vs `active` differ only in case. |
| P1002 | No difference | `Ravi Kumar` vs `ravi kumar` differ only in case; `2200.50` vs `2200.5` are the same number. Its different row position doesn't matter. |
| P1003 | **Mismatch: premium** | `980.00` vs `890.00` are different amounts (digits swapped). |
| P1004 | **Missing** | Present in expected, absent from actual. |
| P1005 | **Mismatch: status** | `Active` vs `Cancelled` are different words, not a case or spacing difference. |
| P1006 | **Unexpected** | Present in actual, absent from expected. |

The unit tests in `data_compare/tests/test_compare.py` cover these rules and their edge cases:

- spacing and case, including spaces inside text, which still count
- numbers written in different ways, and a number vs text
- duplicates in either input, including keys that differ only in case
- a missing key column and an empty key
- a field that only one side has
- empty inputs, and checking that the function doesn't print

## Assumptions

**Part 1:**

- **"Any two products"** means the first two products in the default (name A–Z) order.
- **Successful login** means three checks pass: the URL is `/inventory.html`, the "Products" title is shown, and at least one product is visible.
- **"Complete checkout"** includes pressing Finish. The totals are checked on the overview page first, as the brief asks, and then the confirmation message is checked.
- **Tax:** the test uses the tax value the page shows. It doesn't recalculate the 8% rate, because the brief asks to check total = item total + the tax shown.
- **Amounts** are compared exactly, to the cent. Rounding is not applied, so a wrong total isn't hidden.

**Part 2:**

- **Numbers:** any value that parses as a finite number is compared as a number. So `007` and `7` would be equal. Values like `NaN` or `1_000` are treated as text.
- **Keys** are matched with the same rule as values, ignoring outer spaces and case. So `P1001` and `" p1001 "` are the same key, and two such keys in one file count as a duplicate. The report shows keys as they were written.
- **Columns:** if a field exists in only one of the two rows, it is reported as a mismatch, with `None` for the missing side. Empty text is not treated as equal to a missing field.
- **Key column name:** the key column name must match exactly. CSV header names have their outer spaces removed.
- **CSV errors:** a repeated column name, or a row with more values than columns (usually an unquoted comma), raises a `ValueError`.
- **Row errors:** a row without the key column, or with an empty key, raises a `ValueError` naming the row number and input.

## What I would improve with more time

- **CI:** add a GitHub Actions workflow that runs both parts on every push and saves failure screenshots as build artifacts.
- **Reporting:** record a Playwright trace (`context.tracing`) on failure, and add an HTML report (`pytest-html`).
- **Browsers:** run the suite on Chromium, Firefox and WebKit in CI, and in parallel with `pytest-xdist`.
- **Speed:** log in by setting the session cookie for tests that aren't about login.
- **More scenarios:** empty username or password, missing checkout fields, removing items from the cart, and the `problem_user` account.
- **Code checks:** linting and type checking (`ruff`, `mypy`).
- **Part 2:** per-column rules (for example, a numeric tolerance or case-sensitive codes), mapping column names that differ between the files, and streaming for very large files.

## AI tools used

I used **Claude (Anthropic)** as an assistant for this assignment. I used it to:

- help design the folder structure and page objects
- draft the tests, the comparison function and its unit tests, and this README
- check the public Sauce Demo source code ([saucelabs/sample-app-web](https://github.com/saucelabs/sample-app-web)) for the `data-test` attributes and error messages to use

I reviewed every file and ran both parts on my own machine. I can explain and change any part of the code.
