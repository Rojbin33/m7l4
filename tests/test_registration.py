import pytest
import sqlite3
import os
from registration.registration import create_db, add_user, authenticate_user, display_users

@pytest.fixture(scope="module")
def setup_database():
    """Testlerden önce veri tabanını oluşturmak ve testlerden sonra temizlemek için kullanılan test düzeneği."""
    create_db()
    yield
    try:
        os.remove('users.db')
    except PermissionError:
        pass

@pytest.fixture
def connection():
    """Test sırasında veri tabanı bağlantısı oluşturur ve testten sonra bağlantıyı kapatır."""
    conn = sqlite3.connect('users.db')
    yield conn
    conn.close()

def test_create_db(setup_database, connection):
    """Veri tabanı ve 'users' tablosunun oluşturulmasını test eder."""
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
    table_exists = cursor.fetchone()
    assert table_exists, "'users' tablosu veri tabanında bulunmalıdır."

def test_add_new_user(setup_database, connection):
    """Yeni bir kullanıcının eklenmesini test eder."""
    add_user('testuser', 'testuser@example.com', 'password123')
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='testuser';")
    user = cursor.fetchone()
    assert user, "Kullanıcı veri tabanına eklenmiş olmalıdır."

def test_add_existing_user(setup_database, connection):         
    """Var olan bir kullanıcı adıyla kullanıcı eklemeye çalışmayı test eder."""
    add_user('existinguser', 'existinguser@example.com', 'password123')
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='existinguser';")
    user = cursor.fetchone()
    assert user, "Kullanıcı veri tabanına eklenmiş olmalıdır."

def test_add_existing_user_duplicate(setup_database):
    """Başarılı kullanıcı doğrulamasını test eder."""
    add_user('duplicateuser', 'duplicateuser@example.com', 'password123')
    assert authenticate_user('duplicateuser', 'password123'), "Kullanıcı doğrulanmış olmalıdır."

def test_add_existing_user_duplicate(setup_database):
    """Var olmayan bir kullanıcıyla doğrulama yapmayı test eder."""
    assert not authenticate_user('nonexistentuser', 'somepassword'), "Kullanıcı doğrulanmamalıdır." 

def test_add_existing_user_duplicate(setup_database):
    """Yanlış şifreyle doğrulama yapmayı test eder."""
    add_user('wrongpassworduser', 'wrongpassworduser@example.com', 'password123')
    assert not authenticate_user('wrongpassworduser', 'wrongpassword'), "Kullanıcı doğrulanmamalıdır."

def test_add_existing_user_duplicate(setup_database, connection):
    """Kullanıcı listesinin doğru şekilde görüntülenmesini test eder."""
    add_user('listuser1', 'listuser1@example.com', 'password123')
    add_user('listuser2', 'listuser2@example.com', 'password123')
    users = display_users()
    assert 'listuser1' in users, "listuser1 kullanıcı listesinde bulunmalıdır."
    assert 'listuser2' in users, "listuser2 kullanıcı listesinde bulunmalıdır."

# İşte yazabileceğiniz bazı testler:
"""
Var olan bir kullanıcı adıyla kullanıcı eklemeye çalışmayı test etme.
Başarılı kullanıcı doğrulamasını test etme.
Var olmayan bir kullanıcıyla doğrulama yapmayı test etme.
Yanlış şifreyle doğrulama yapmayı test etme.
Kullanıcı listesinin doğru şekilde görüntülenmesini test etme.
"""
