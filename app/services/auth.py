import hashlib
import hmac
import secrets


class AuthService:
    ITERATIONS = 310000
    ALGORITHM = "pbkdf2_sha256"

    def __init__(self, connection):
        self.connection = connection
        self.ensure_schema()

    def ensure_schema(self):
        """Ensure the user table has the columns required for authentication."""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    ALTER TABLE app_users
                    ADD COLUMN IF NOT EXISTS is_active BOOLEAN
                    NOT NULL DEFAULT TRUE;
                """)

                cursor.execute("""
                    ALTER TABLE app_users
                    ADD COLUMN IF NOT EXISTS last_login TIMESTAMP;
                """)

            self.connection.commit()

        except Exception:
            self.connection.rollback()
            raise

    @staticmethod
    def hash_password(password):
        """Securely hash a password using PBKDF2 and a random salt."""
        if not isinstance(password, str) or not password:
            raise ValueError("Password cannot be empty.")

        salt = secrets.token_bytes(16)

        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            AuthService.ITERATIONS
        )

        return (
            f"{AuthService.ALGORITHM}$"
            f"{AuthService.ITERATIONS}$"
            f"{salt.hex()}$"
            f"{password_hash.hex()}"
        )

    @staticmethod
    def verify_password(password, stored_hash):
        """Verify a password against its stored hash."""
        try:
            algorithm, iterations, salt_hex, hash_hex = stored_hash.split("$")

            if algorithm != AuthService.ALGORITHM:
                return False

            salt = bytes.fromhex(salt_hex)
            expected_hash = bytes.fromhex(hash_hex)

            actual_hash = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                salt,
                int(iterations)
            )

            return hmac.compare_digest(actual_hash, expected_hash)

        except (ValueError, TypeError, AttributeError):
            return False

    def has_configured_admin(self):
        """Check whether an administrator account with a valid hash exists."""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    SELECT EXISTS (
                        SELECT 1
                        FROM app_users
                        WHERE role = 'ADMIN'
                          AND is_active = TRUE
                          AND password_hash LIKE 'pbkdf2_sha256$%'
                    );
                """)

                result = cursor.fetchone()
                return bool(result[0])

        except Exception:
            self.connection.rollback()
            raise

    def create_first_admin(self, full_name, username, password):
        """Create the first administrator account."""
        full_name = full_name.strip()
        username = username.strip().lower()

        if not full_name or not username or not password:
            return False, "All fields are required."

        try:
            if self.has_configured_admin():
                return False, "An administrator account is already configured."

            password_hash = self.hash_password(password)

            with self.connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO app_users (
                        full_name,
                        username,
                        password_hash,
                        role,
                        is_active
                    )
                    VALUES (%s, %s, %s, 'ADMIN', TRUE)
                    RETURNING user_id;
                """, (full_name, username, password_hash))

                user_id = cursor.fetchone()[0]

            self.connection.commit()

            return True, f"Administrator account created successfully. User ID: {user_id}"

        except Exception as error:
            self.connection.rollback()
            return False, str(error)

    def authenticate(self, username, password):
        """Authenticate a user and return their account details."""
        username = username.strip().lower()

        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        user_id,
                        full_name,
                        username,
                        password_hash,
                        role,
                        is_active
                    FROM app_users
                    WHERE LOWER(username) = %s
                    LIMIT 1;
                """, (username,))

                user = cursor.fetchone()

                if not user:
                    return None

                user_id, full_name, db_username, password_hash, role, is_active = user

                if not is_active:
                    return None

                if not self.verify_password(password, password_hash):
                    return None

                cursor.execute("""
                    UPDATE app_users
                    SET last_login = CURRENT_TIMESTAMP
                    WHERE user_id = %s;
                """, (user_id,))

            self.connection.commit()

            return {
                "user_id": user_id,
                "full_name": full_name,
                "username": db_username,
                "role": role,
            }

        except Exception:
            self.connection.rollback()
            raise

    def create_user(self, full_name, username, password, role):
        """Create an additional staff account."""
        full_name = full_name.strip()
        username = username.strip().lower()
        role = role.strip().upper()

        allowed_roles = ("ADMIN", "PHARMACIST", "CASHIER")

        if not full_name or not username or not password:
            return False, "All fields are required."

        if role not in allowed_roles:
            return False, "Invalid staff role."

        try:
            password_hash = self.hash_password(password)

            with self.connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO app_users (
                        full_name,
                        username,
                        password_hash,
                        role,
                        is_active
                    )
                    VALUES (%s, %s, %s, %s, TRUE)
                    RETURNING user_id;
                """, (full_name, username, password_hash, role))

                user_id = cursor.fetchone()[0]

            self.connection.commit()
            return True, f"Staff account created successfully. User ID: {user_id}"

        except Exception as error:
            self.connection.rollback()
            return False, str(error)

    def set_user_active(self, user_id, is_active):
        """Activate or deactivate a staff account."""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    UPDATE app_users
                    SET is_active = %s
                    WHERE user_id = %s;
                """, (bool(is_active), user_id))

                updated = cursor.rowcount

            self.connection.commit()

            if updated == 0:
                return False, "Staff account was not found."

            return True, "Staff account updated successfully."

        except Exception as error:
            self.connection.rollback()
            return False, str(error)

    def get_users(self):
        """Return all staff accounts."""
        try:
            with self.connection.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        user_id,
                        full_name,
                        username,
                        role,
                        is_active,
                        last_login
                    FROM app_users
                    ORDER BY user_id;
                """)

                return cursor.fetchall()

        except Exception:
            self.connection.rollback()
            raise