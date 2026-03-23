import hashlib
import sqlite3

class AuthManager:
    def __init__(self, db_manager):
        self.db = db_manager
        self.current_user = None  # Tracks session: {'id', 'username', 'role'}
        self._bootstrap_admin()

    def _hash_password(self, password):
        """Standard SHA-256 hashing. Essential for Offline-First security."""
        return hashlib.sha256(password.encode()).hexdigest()

    def _bootstrap_admin(self):
        """Ensures at least one Admin exists so you aren't locked out."""
        check = self.db.execute_query("SELECT * FROM users WHERE username = 'admin'")
        if not check:
            hashed_pw = self._hash_password("admin123")
            self.db.execute_query(
                "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                ("admin", hashed_pw, "Admin"), commit=True
            )
            print("[AUTH] System Initialized. Default: admin / admin123")

    def login(self, username, password):
        """Verifies credentials and starts a session."""
        hashed_pw = self._hash_password(password)
        query = "SELECT id, username, role FROM users WHERE username = ? AND password = ?"
        result = self.db.execute_query(query, (username, hashed_pw))

        if result:
            user_data = result[0]
            self.current_user = {
                "id": user_data[0],
                "username": user_data[1],
                "role": user_data[2]
            }
            return True
        return False

    def logout(self):
        """Ends the current session."""
        self.current_user = None

    def check_permission(self, required_role):
        """
        Role Hierarchy: Admin (3) > Manager (2) > Staff (1)
        Prevents unauthorized users from accessing sensitive buttons.
        """
        if not self.current_user:
            return False
        
        ranks = {"Admin": 3, "Manager": 2, "Staff": 1}
        user_rank = ranks.get(self.current_user['role'], 0)
        target_rank = ranks.get(required_role, 0)
        
        return user_rank >= target_rank

    def create_new_user(self, username, password, role="Staff"):
        """Admin-only function to expand the team."""
        if not self.check_permission("Admin"):
            return False, "Access Denied: Admins only."
        
        hashed = self._hash_password(password)
        query = "INSERT INTO users (username, password, role) VALUES (?, ?, ?)"
        success = self.db.execute_query(query, (username, hashed, role), commit=True)
        return (True, "User Created") if success is not None else (False, "Username taken")