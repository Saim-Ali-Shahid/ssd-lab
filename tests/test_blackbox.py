# Black box: only HTTP requests and responses, no knowledge of the code
import pytest
from app_secure import app

def login(user, pw):
    c = app.test_client()
    c.post("/", data={"username": user, "password": pw})
    return c

@pytest.mark.parametrize("url,code", [("/result/1", 200), ("/result/2", 403),
                                      ("/admin", 403), ("/result/99", 404)])
def test_student_access(url, code):
    assert login("ali", "ali123").get(url).status_code == code

def test_sql_injection_rejected():
    r = app.test_client().post("/", data={"username": "admin'--", "password": "x"})
    assert r.status_code == 401

def test_xss_is_escaped():
    r = app.test_client().get("/search?q=<script>alert(1)</script>")
    assert b"<script>" not in r.data


def test_visitor_not_logged_in():
    c = app.test_client()
    assert c.get("/result/1").status_code == 302   # redirected to the login page
    assert c.get("/admin").status_code == 403      # no role, so denied


def test_admin_access():
    c = login("admin", "admin123")
    assert c.get("/admin").status_code == 200      # admin opens the panel
    assert c.get("/result/2").status_code == 200   # admin may view any result
