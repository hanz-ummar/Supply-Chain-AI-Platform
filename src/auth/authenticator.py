"""
Supply Chain AI Platform - User Authentication & Role Management

Provides simple but effective authentication for enterprise deployment.
Supports multiple roles with different access levels.
"""

import hashlib
import streamlit as st
from typing import Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum


class UserRole(Enum):
    """User roles with different access levels."""
    ADMIN = "admin"
    MANAGER = "manager"
    VIEWER = "viewer"


@dataclass
class User:
    """User data class."""
    username: str
    role: UserRole
    display_name: str
    
    def is_admin(self) -> bool:
        return self.role == UserRole.ADMIN
    
    def can_use_chat(self) -> bool:
        """Only Admin and Manager can use AI chat."""
        return self.role in [UserRole.ADMIN, UserRole.MANAGER]
    
    def can_export(self) -> bool:
        """Only Admin and Manager can export reports."""
        return self.role in [UserRole.ADMIN, UserRole.MANAGER]
    
    def can_run_analysis(self) -> bool:
        """Only Admin and Manager can run analysis."""
        return self.role in [UserRole.ADMIN, UserRole.MANAGER]
    
    def can_view_financials(self) -> bool:
        """All roles can view financials (but could be restricted)."""
        return True


# Default users - In production, this would come from a database
DEFAULT_USERS = {
    "admin": {
        "password_hash": hashlib.sha256("admin123".encode()).hexdigest(),
        "role": UserRole.ADMIN,
        "display_name": "Administrator"
    },
    "manager": {
        "password_hash": hashlib.sha256("manager123".encode()).hexdigest(),
        "role": UserRole.MANAGER,
        "display_name": "Supply Chain Manager"
    },
    "viewer": {
        "password_hash": hashlib.sha256("viewer123".encode()).hexdigest(),
        "role": UserRole.VIEWER,
        "display_name": "Report Viewer"
    }
}


class Authenticator:
    """Handles user authentication and session management."""
    
    def __init__(self, users: Dict[str, Dict[str, Any]] = None):
        """Initialize authenticator with user database."""
        self.users = users or DEFAULT_USERS
    
    def _hash_password(self, password: str) -> str:
        """Hash password using SHA-256."""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def authenticate(self, username: str, password: str) -> Optional[User]:
        """
        Authenticate user with username and password.
        
        Returns:
            User object if authentication successful, None otherwise
        """
        username = username.lower().strip()
        
        if username not in self.users:
            return None
        
        user_data = self.users[username]
        password_hash = self._hash_password(password)
        
        if password_hash != user_data["password_hash"]:
            return None
        
        return User(
            username=username,
            role=user_data["role"],
            display_name=user_data["display_name"]
        )
    
    def login(self, username: str, password: str) -> bool:
        """
        Attempt to log in user and store in session.
        
        Returns:
            True if login successful, False otherwise
        """
        user = self.authenticate(username, password)
        
        if user:
            st.session_state["authenticated"] = True
            st.session_state["user"] = user
            st.session_state["username"] = user.username
            st.session_state["user_role"] = user.role.value
            st.session_state["display_name"] = user.display_name
            return True
        
        return False
    
    def logout(self):
        """Log out current user and clear session."""
        keys_to_clear = ["authenticated", "user", "username", "user_role", "display_name"]
        for key in keys_to_clear:
            if key in st.session_state:
                del st.session_state[key]
    
    def is_authenticated(self) -> bool:
        """Check if user is currently authenticated."""
        return st.session_state.get("authenticated", False)
    
    def get_current_user(self) -> Optional[User]:
        """Get currently logged in user."""
        return st.session_state.get("user")


def render_login_page():
    """Render the login page UI."""
    
    # Custom CSS for login page
    st.markdown("""
        <style>
        .login-container {
            max-width: 400px;
            margin: 0 auto;
            padding: 2rem;
        }
        .login-header {
            text-align: center;
            margin-bottom: 2rem;
        }
        .login-header h1 {
            color: #1e293b;
            font-size: 1.8rem;
            margin-bottom: 0.5rem;
        }
        .login-header p {
            color: #64748b;
            font-size: 0.9rem;
        }
        .credentials-box {
            background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
            border: 1px solid #bae6fd;
            border-radius: 8px;
            padding: 1rem;
            margin-top: 1.5rem;
            font-size: 0.85rem;
        }
        .credentials-box h4 {
            color: #0369a1;
            margin-bottom: 0.5rem;
            font-size: 0.9rem;
        }
        .credential-item {
            display: flex;
            justify-content: space-between;
            padding: 0.3rem 0;
            border-bottom: 1px dashed #bae6fd;
        }
        .credential-item:last-child {
            border-bottom: none;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Center the login form
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("""
            <div class="login-header">
                <h1>🔐 Supply Chain AI Platform</h1>
                <p>Enterprise Analytics & Intelligence</p>
            </div>
        """, unsafe_allow_html=True)
        
        # Login form
        with st.form("login_form"):
            username = st.text_input("👤 Username", placeholder="Enter username")
            password = st.text_input("🔑 Password", type="password", placeholder="Enter password")
            
            col_a, col_b = st.columns(2)
            with col_a:
                submit = st.form_submit_button("🚀 Login", use_container_width=True, type="primary")
            with col_b:
                # Empty for spacing
                pass
            
            if submit:
                if username and password:
                    auth = Authenticator()
                    if auth.login(username, password):
                        st.success(f"✅ Welcome, {st.session_state['display_name']}!")
                        st.rerun()
                    else:
                        st.error("❌ Invalid username or password")
                else:
                    st.warning("⚠️ Please enter both username and password")
        
        # Demo credentials info
        st.markdown("""
            <div class="credentials-box">
                <h4>🔑 Demo Credentials</h4>
                <div class="credential-item">
                    <span><strong>Admin:</strong></span>
                    <span>admin / admin123</span>
                </div>
                <div class="credential-item">
                    <span><strong>Manager:</strong></span>
                    <span>manager / manager123</span>
                </div>
                <div class="credential-item">
                    <span><strong>Viewer:</strong></span>
                    <span>viewer / viewer123</span>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        # Role descriptions
        with st.expander("ℹ️ Role Permissions"):
            st.markdown("""
            | Role | Analysis | Chat | Export | View |
            |------|----------|------|--------|------|
            | **Admin** | ✅ | ✅ | ✅ | ✅ |
            | **Manager** | ✅ | ✅ | ✅ | ✅ |
            | **Viewer** | ❌ | ❌ | ❌ | ✅ |
            """)


def render_user_info_sidebar():
    """Render user info and logout button in sidebar."""
    user = st.session_state.get("user")
    
    if user:
        st.sidebar.markdown("---")
        st.sidebar.markdown(f"👤 **{user.display_name}**")
        st.sidebar.markdown(f"🏷️ Role: `{user.role.value.upper()}`")
        
        if st.sidebar.button("🚪 Logout", use_container_width=True):
            auth = Authenticator()
            auth.logout()
            st.rerun()


def check_authentication() -> bool:
    """
    Check if user is authenticated. If not, render login page.
    
    Returns:
        True if authenticated, False if login page was rendered
    """
    auth = Authenticator()
    
    if not auth.is_authenticated():
        render_login_page()
        return False
    
    return True


def get_current_user() -> Optional[User]:
    """Get the currently logged in user."""
    return st.session_state.get("user")


def logout():
    """Log out the current user."""
    auth = Authenticator()
    auth.logout()


def require_permission(permission: str) -> bool:
    """
    Check if current user has a specific permission.
    
    Args:
        permission: One of "chat", "export", "analysis", "financials"
    
    Returns:
        True if user has permission, False otherwise
    """
    user = get_current_user()
    
    if not user:
        return False
    
    permission_map = {
        "chat": user.can_use_chat,
        "export": user.can_export,
        "analysis": user.can_run_analysis,
        "financials": user.can_view_financials
    }
    
    check_func = permission_map.get(permission)
    return check_func() if check_func else False
