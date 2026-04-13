from instagrapi import Client
import getpass

def main():
    cl = Client()

    print("=== Instagram Unfollowers Scanner ===\n")
    username = input("Enter your Instagram username: ")
    password = getpass.getpass("Enter your password (hidden): ")

    print("\nLogging in...")

    try:
        cl.login(username, password)
    except Exception as e:
        print(f"Login failed: {e}")
        return

    print("Logged in successfully.\n")

    user_id = cl.user_id_from_username(username)

    print("Fetching following list... (this may take a moment)")
    following = cl.user_following(user_id)

    print("Fetching followers list... (this may take a moment)")
    followers = cl.user_followers(user_id)

    not_following_back = {
        uid: user
        for uid, user in following.items()
        if uid not in followers
    }

    print(f"\n{'='*40}")
    print(f"You follow:              {len(following)}")
    print(f"Follow you back:         {len(following) - len(not_following_back)}")
    print(f"Not following you back:  {len(not_following_back)}")
    print(f"{'='*40}\n")

    if not not_following_back:
        print("Everyone follows you back!")
        return

    print("Accounts NOT following you back:\n")
    for i, (uid, user) in enumerate(not_following_back.items(), 1):
        print(f"{i}. @{user.username}  →  https://instagram.com/{user.username}")

    # Save to file
    save = input("\nSave results to a text file? (y/n): ").strip().lower()
    if save == "y":
        filename = f"unfollowers_{username}.txt"
        with open(filename, "w") as f:
            f.write(f"Instagram Unfollowers for @{username}\n")
            f.write(f"{'='*40}\n")
            f.write(f"Not following back: {len(not_following_back)}\n\n")
            for uid, user in not_following_back.items():
                f.write(f"@{user.username} - https://instagram.com/{user.username}\n")
        print(f"Saved to {filename}")

    # Save session to avoid re-logging in next time
    cl.dump_settings("session.json")
    print("\nSession saved. Next run will be faster.")

if __name__ == "__main__":
    main()