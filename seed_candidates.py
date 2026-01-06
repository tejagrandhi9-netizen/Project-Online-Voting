import mysql.connector
from mysql.connector import Error
from werkzeug.security import generate_password_hash

def seed_candidates():
    candidates_data = [
        {"name": "Nisthanth", "party": "Progressive Alliance", "symbol": "☀️", "position": "President", "bio": "Focusing on education reform and digital literacy for all."},
        {"name": "G teja", "party": "National Development Party", "symbol": "🌳", "position": "President", "bio": "Sustainable development and green energy initiatives."},
        {"name": "VEnu gopal", "party": "Tech Forward", "symbol": "🚀", "position": "President", "bio": "Modernizing infrastructure through technology and innovation."},
        {"name": "Datta danesh", "party": "Liberty Union", "symbol": "🗽", "position": "President", "bio": "Advocating for individual freedoms and small business support."},
        {"name": "Praveen knd", "party": "Farmers Voice", "symbol": "🚜", "position": "President", "bio": "Supporting agriculture and rural economic growth."},
        {"name": "Subba rao", "party": "Women's Empowerment Front", "symbol": "👩‍💼", "position": "President", "bio": "Equal opportunities and safety for women in the workplace."},
        {"name": "Badri", "party": "Labor Party", "symbol": "🔨", "position": "President", "bio": "Fair wages and better working conditions for the workforce."},
        {"name": "Tharun", "party": "Global Citizen Group", "symbol": "🌍", "position": "President", "bio": "Addressing climate change and international cooperation."},
        {"name": "Rakesh", "party": "Unity Coalition", "symbol": "🤝", "position": "President", "bio": "Bridging communities and fostering social harmony."},
        {"name": "Praneeth", "party": "Future Systems", "symbol": "💻", "position": "President", "bio": "Digital governance and efficient public services."}
    ]

    try:
        conn = mysql.connector.connect(
            host='localhost',
            user='root',
            password='root',
            database='votingapp'
        )
        if conn.is_connected():
            cursor = conn.cursor()
            
            print("Clearing existing candidates to avoid duplicates...")
            # Optional: Clear existing candidates for clean slate?
            # Let's just create new users. If username exists, we skip or append random number.
            # actually better to just try/except the insert.

            default_pass = generate_password_hash("password123")

            count = 0
            for cand in candidates_data:
                # Generate unique username
                username = cand['name'].lower().replace(" ", "") + "_cand"
                
                try:
                    # 1. Insert into users
                    cursor.execute(
                        "INSERT INTO users (username, password, role, full_name, email) VALUES (%s, %s, %s, %s, %s)",
                        (username, default_pass, 'candidate', cand['name'], f"{username}@example.com")
                    )
                    user_id = cursor.lastrowid
                    
                    # 2. Insert into candidates using the new column 'symbol'
                    cursor.execute(
                        "INSERT INTO candidates (user_id, position, party, symbol, bio) VALUES (%s, %s, %s, %s, %s)",
                        (user_id, cand['position'], cand['party'], cand['symbol'], cand['bio'])
                    )
                    count += 1
                    print(f"Added {cand['name']}")
                except Error as e:
                    print(f"Skipping {cand['name']}: {e}")

            conn.commit()
            cursor.close()
            conn.close()
            print(f"Successfully seeded {count} candidates.")

    except Error as e:
        print(f"Database Error: {e}")

if __name__ == '__main__':
    seed_candidates()
