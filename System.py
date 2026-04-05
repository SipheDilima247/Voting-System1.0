import sqlite3
import getpass
from datetime import datetime

# Database setup
conn = sqlite3.connect('voting_system.db')
cursor = conn.cursor()

# Create tables if not exist
cursor.execute('''
CREATE TABLE IF NOT EXISTS voters (
    id TEXT PRIMARY KEY,
    name TEXT,
    is_citizen BOOLEAN,
    is_registered BOOLEAN,
    region TEXT,
    voted_national BOOLEAN DEFAULT 0,
    voted_regional BOOLEAN DEFAULT 0
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS national_votes (
    candidate TEXT PRIMARY KEY,
    votes INTEGER DEFAULT 0
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS regional_votes (
    region TEXT,
    candidate TEXT,
    votes INTEGER DEFAULT 0,
    PRIMARY KEY (region, candidate)
)
''')

conn.commit()

# Sample data (for testing) - In real system, this would be populated externally
sample_voters = [
    ('1234567890987', 'Alice Johnson', 1, 1, 'North'),
    ('ID456', 'Bob Smith', 1, 1, 'South'),
    ('ID789', 'Carol Lee', 1, 0, 'East'),  # Not registered
    ('ID101', 'David Kim', 0, 1, 'West')   # Not citizen
]

for voter in sample_voters:
    cursor.execute('''
    INSERT OR IGNORE INTO voters (id, name, is_citizen, is_registered, region)
    VALUES (?, ?, ?, ?, ?)
    ''', voter)

# National candidates
national_candidates = {
    "1": "National Candidate A (Party X)",
    "2": "National Candidate B (Party Y)",
    "3": "National Candidate C (Party Z)"
}

for candidate in national_candidates.values():
    cursor.execute('''
    INSERT OR IGNORE INTO national_votes (candidate)
    VALUES (?)
    ''', (candidate,))

# Regional candidates
regional_candidates = {
    "North": {
        "1": "North Regional Candidate 1 (Party X)",
        "2": "North Regional Candidate 2 (Party Y)"
    },
    "South": {
        "1": "South Regional Candidate 1 (Party X)",
        "2": "South Regional Candidate 2 (Party Z)"
    },
    "East": {
        "1": "East Regional Candidate 1 (Party Y)",
        "2": "East Regional Candidate 2 (Party Z)"
    },
    "West": {
        "1": "West Regional Candidate 1 (Party X)",
        "2": "West Regional Candidate 2 (Party Y)"
    }
}

for region, candidates in regional_candidates.items():
    for candidate in candidates.values():
        cursor.execute('''
        INSERT OR IGNORE INTO regional_votes (region, candidate)
        VALUES (?, ?)
        ''', (region, candidate))

conn.commit()


def simulate_biometric_scan():
    print("Simulating biometric scan (fingerprint/face)...")
    input("Press Enter after 'scanning'...")  # Simulate
    return True  # Always pass in simulation


def verify_voter(voter_id):
    cursor.execute('''
    SELECT is_citizen, is_registered, region, voted_national, voted_regional
    FROM voters WHERE id = ?
    ''', (voter_id,))
    result = cursor.fetchone()
    if not result:
        return False, "Voter ID not found."
    is_citizen, is_registered, region, voted_national, voted_regional = result
    if not is_citizen:
        return False, "Not a citizen."
    if not is_registered:
        return False, "Not registered to vote."
    return True, (region, voted_national, voted_regional)


def display_candidates(election_type, region=None):
    print(f"\n=== {election_type.upper()} CANDIDATES ===")
    if election_type == "national":
        candidates = national_candidates
    else:
        candidates = regional_candidates.get(region, {})
    for key, name in candidates.items():
        print(f"{key}. {name}")
    print("==================\n")
    return candidates


def cast_vote(election_type, candidate, region=None):
    if election_type == "national":
        cursor.execute('''
        UPDATE national_votes SET votes = votes + 1 WHERE candidate = ?
        ''', (candidate,))
    else:
        cursor.execute('''
        UPDATE regional_votes SET votes = votes + 1 WHERE region = ? AND candidate = ?
        ''', (region, candidate))
    conn.commit()


def mark_as_voted(voter_id, election_type):
    if election_type == "national":
        cursor.execute(
            'UPDATE voters SET voted_national = 1 WHERE id = ?', (voter_id,))
    else:
        cursor.execute(
            'UPDATE voters SET voted_regional = 1 WHERE id = ?', (voter_id,))
    conn.commit()


def send_sms_confirmation(voter_id):
    # In real system, use Twilio or similar. Here, simulate.
    print(
        f"SMS sent to {voter_id}: Your vote has been confirmed on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}.")


def voter_menu():
    print("Welcome to the Advanced Voting System!")
    voter_id = input(
        "Enter your Voter ID (or type 'admin' for admin login): ").strip()

    if voter_id.lower() == 'admin':
        admin_login()
        return

    # Simulate biometric/ID scan
    if not simulate_biometric_scan():
        print("Biometric scan failed.")
        return

    verified, info = verify_voter(voter_id)
    if not verified:
        print(f"⚠️ Verification failed: {info}")
        return
    region, voted_national, voted_regional = info

    if voted_national and voted_regional:
        print("⚠️ You have already voted in both elections.")
        return

    # Vote in sequence: National first, then Regional (or vice versa if preferred)
    elections = [("national", voted_national), ("regional", voted_regional)]

    for election_type, has_voted in elections:
        if has_voted:
            print(f"You have already voted in the {election_type} election.")
            continue

        display_candidates(
            election_type, region if election_type == "regional" else None)

        while True:
            choice = input(
                f"Enter the number of your chosen {election_type} candidate (or 'q' to skip): ").strip()

            if choice == 'q':
                print(f"Skipping {election_type} election.")
                break

            candidates = display_candidates(
                election_type, region if election_type == "regional" else None)  # Get dict
            if choice in candidates:
                selected = candidates[choice]
                confirm = input(
                    f"You selected: {selected}\nConfirm your vote? (yes/no): ").strip().lower()
                if confirm in ['yes', 'y']:
                    cast_vote(election_type, selected,
                              region if election_type == "regional" else None)
                    mark_as_voted(voter_id, election_type)
                    print(f"✅ Your {election_type} vote has been recorded.")
                    break
                else:
                    print("Vote cancelled. Please select again.")
            else:
                print("Invalid choice.")

    # If any vote was cast, confirm
    cursor.execute(
        'SELECT voted_national, voted_regional FROM voters WHERE id = ?', (voter_id,))
    updated = cursor.fetchone()
    if any(updated):
        print("All votes submitted successfully.")
        send_sms_confirmation(voter_id)


def admin_login():
    password = getpass.getpass("Enter admin password: ")
    if password == "admin123":  # Change in production!
        show_results()
    else:
        print("❌ Incorrect password!")


def show_results():
    print("\n" + "="*50)
    print("           ELECTION RESULTS")
    print("="*50)

    # National
    print("\nNATIONAL ELECTION:")
    cursor.execute('SELECT candidate, votes FROM national_votes')
    national_results = cursor.fetchall()
    total_national = sum(v[1] for v in national_results)
    for candidate, votes in sorted(national_results, key=lambda x: x[1], reverse=True):
        percentage = (votes / total_national *
                      100) if total_national > 0 else 0
        print(f"{candidate:30} | {votes:3} votes | {percentage:5.1f}%")

    # Regional
    print("\nREGIONAL ELECTIONS:")
    for region in regional_candidates:
        print(f"\n{region.upper()}:")
        cursor.execute(
            'SELECT candidate, votes FROM regional_votes WHERE region = ?', (region,))
        regional_results = cursor.fetchall()
        total_regional = sum(v[1] for v in regional_results)
        for candidate, votes in sorted(regional_results, key=lambda x: x[1], reverse=True):
            percentage = (votes / total_regional *
                          100) if total_regional > 0 else 0
            print(f"{candidate:30} | {votes:3} votes | {percentage:5.1f}%")

    print("="*50)


def main():
    print("🏛️  Advanced Voting System v2.0")
    print("Uses SQLite for persistence. Sample voters: ID123 (North), ID456 (South), etc.\n")

    while True:
        voter_menu()

        again = input(
            "\nWould another voter like to vote? (yes/no): ").strip().lower()
        if again not in ['yes', 'y']:
            print("Voting session ended. Thank you!")
            # Optional: show final results
            # show_results()
            break

    conn.close()


if __name__ == "__main__":
    main()
