-- CHECK USERS
-- See all registered users, including admins, voters, and candidates
SELECT * FROM users;

-- CHECK CANDIDATES
-- See detailed info about candidates (Party, Symbol, Bio)
SELECT * FROM candidates;

-- CHECK CANDIDATE NAMES
-- Join the tables to see the Name next to the Party/Symbol
SELECT u.full_name, c.party, c.symbol, c.position, c.bio 
FROM candidates c 
JOIN users u ON c.user_id = u.id;

-- CHECK VOTES (Initially empty)
SELECT * FROM votes;
