from playwright.sync_api import sync_playwright
import time

BASE_URL = "https://letterboxd.com"

# Your actual Chrome path
CHROME_PATH = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"

def get_users(page, username, list_type):
    users = set()
    page_num = 1

    while True:
        url = f"{BASE_URL}/{username}/{list_type}/page/{page_num}/"
        page.goto(url, wait_until="load", timeout=60000)
        time.sleep(1)

        entries = page.query_selector_all(".table-person .name")

        if not entries:
            break

        for entry in entries:
            name = entry.inner_text().strip()
            if name:
                users.add(name)

        print(f"  Page {page_num} of {list_type}... ({len(users)} so far)")
        page_num += 1
        time.sleep(0.5)

    return users


def main():
    print("=== Letterboxd Unfollowers Scanner ===\n")
    username = input("Enter Your Username: ").strip()

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME_PATH,  # Use real Chrome
            headless=False,
            args=["--disable-blink-features=AutomationControlled"]
        )

        context = browser.new_context(
            viewport={"width": 1280, "height": 800},
        )

        page = context.new_page()

        print("\nOpening Letterboxd in your real Chrome browser...")
        print("=" * 45)
        print(">> Log in manually in the browser window.")
        print(">> Script will auto-detect when you're in.")
        print("=" * 45 + "\n")

        page.goto(f"{BASE_URL}/sign-in/", wait_until="load", timeout=60000)

        print("Waiting for you to log in...")
        while True:
            try:
                current_url = page.url
                # Check if we've left the sign-in page
                if "sign-in" not in current_url and "letterboxd.com" in current_url:
                    break
                # Also check for logged-in nav element
                logged_in = page.query_selector("a[href*='/profile/']") or \
                            page.query_selector(".main-nav-account") or \
                            page.query_selector("a[data-person]")
                if logged_in:
                    break
            except Exception:
                pass
            time.sleep(2)

        print("Logged in! Starting scan...\n")
        time.sleep(2)

        print(f"Fetching people @{username} follows...")
        following = get_users(page, username, "following")

        print(f"\nFetching @{username}'s followers...")
        followers = get_users(page, username, "followers")

        browser.close()

    not_following_back = following - followers

    print(f"\n{'='*40}")
    print(f"You follow:              {len(following)}")
    print(f"Follow you back:         {len(following) - len(not_following_back)}")
    print(f"Not following you back:  {len(not_following_back)}")
    print(f"{'='*40}\n")

    if not not_following_back:
        print("Everyone follows you back! 🎉")
        return

    print("Accounts NOT following you back:\n")
    for i, user in enumerate(sorted(not_following_back), 1):
        print(f"{i}. {user}  →  {BASE_URL}/{user}/")


    save = input("\nSave to text file? (y/n): ").strip().lower()
    if save == "y":
        filename = f"letterboxd_unfollowers_{username}.txt"
        with open(filename, "w") as f:
            f.write(f"Letterboxd Unfollowers for @{username}\n")
            f.write(f"{'='*40}\n")
            f.write(f"Not following back: {len(not_following_back)}\n\n")
            for user in sorted(not_following_back):
                f.write(f"{user}  →  {BASE_URL}/{user}/\n")
        print(f"Saved to {filename}")

if __name__ == "__main__":
    main()