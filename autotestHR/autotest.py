"""
Автотесты для HR-системы управления сотрудниками
Полный набор тестов в одном файле

Запуск: python -m pytest test_hr_system.py -v
"""

import os
import json
import time
import requests
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from faker import Faker

# ============================================================================
# КОНФИГУРАЦИЯ
# ============================================================================

@dataclass
class TestConfig:
    BASE_URL: str = os.getenv("BASE_URL", "http://localhost:8000")
    API_PREFIX: str = "/api"

    ADMIN_USERNAME: str = os.getenv("ADMIN_USERNAME", "admin")
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "admin123")

    HR_USERNAME: str = os.getenv("HR_USERNAME", "hr_user")
    HR_PASSWORD: str = os.getenv("HR_PASSWORD", "hr123")

    MANAGER_USERNAME: str = os.getenv("MANAGER_USERNAME", "manager")
    MANAGER_PASSWORD: str = os.getenv("MANAGER_PASSWORD", "manager123")

    EMPLOYEE_USERNAME: str = os.getenv("EMPLOYEE_USERNAME", "employee")
    EMPLOYEE_PASSWORD: str = os.getenv("EMPLOYEE_PASSWORD", "employee123")

    REQUEST_TIMEOUT: int = 30

config = TestConfig()
faker = Faker("ru_RU")


# ============================================================================
# МОДЕЛИ ДАННЫХ
# ============================================================================

@dataclass
class User:
    id: int
    username: str
    email: str
    role: str
    employee_id: Optional[int] = None
    is_blocked: bool = False


@dataclass
class AuthResponse:
    access_token: str
    token_type: str
    user: User

    @classmethod
    def from_dict(cls, data: dict) -> "AuthResponse":
        user_data = data.get("user", {})
        user = User(
            id=user_data.get("id"),
            username=user_data.get("username"),
            email=user_data.get("email"),
            role=user_data.get("role"),
            employee_id=user_data.get("employee_id"),
            is_blocked=user_data.get("is_blocked", False),
        )
        return cls(
            access_token=data.get("access_token"),
            token_type=data.get("token_type"),
            user=user,
        )


@dataclass
class Employee:
    id: Optional[int] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    middle_name: Optional[str] = None
    position_id: Optional[int] = None
    department_id: Optional[int] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    hire_date: Optional[str] = None
    is_active: bool = True
    personnel_number: Optional[str] = None
    birth_date: Optional[str] = None
    education: Optional[str] = None
    specialty: Optional[str] = None
    experience: Optional[str] = None
    address: Optional[str] = None

    def to_dict(self) -> dict:
        mapping = {
            "first_name": "firstName",
            "last_name": "lastName",
            "middle_name": "middleName",
            "position_id": "positionId",
            "department_id": "departmentId",
            "hire_date": "hireDate",
            "is_active": "isActive",
            "personnel_number": "personnelNumber",
            "birth_date": "birthDate",
        }
        result = {}
        for attr, value in self.__dict__.items():
            if value is not None:
                key = mapping.get(attr, attr)
                result[key] = value
        return result

    @classmethod
    def from_dict(cls, data: dict) -> "Employee":
        mapping = {
            "id": "id",
            "firstName": "first_name",
            "lastName": "last_name",
            "middleName": "middle_name",
            "positionId": "position_id",
            "departmentId": "department_id",
            "email": "email",
            "phone": "phone",
            "hireDate": "hire_date",
            "isActive": "is_active",
            "personnelNumber": "personnel_number",
            "birthDate": "birth_date",
            "education": "education",
            "specialty": "specialty",
            "experience": "experience",
            "address": "address",
        }
        kwargs = {}
        for json_key, attr_name in mapping.items():
            if json_key in data:
                kwargs[attr_name] = data[json_key]
        return cls(**kwargs)


@dataclass
class Vacation:
    id: Optional[int] = None
    employee_id: Optional[int] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    type: str = "annual"
    status: str = "pending"
    reason: Optional[str] = None
    approved_by: Optional[int] = None

    def to_dict(self) -> dict:
        mapping = {
            "employee_id": "employeeId",
            "start_date": "startDate",
            "end_date": "endDate",
            "approved_by": "approvedBy",
        }
        result = {}
        for attr, value in self.__dict__.items():
            if value is not None:
                key = mapping.get(attr, attr)
                result[key] = value
        return result

    @classmethod
    def from_dict(cls, data: dict) -> "Vacation":
        mapping = {
            "id": "id",
            "employeeId": "employee_id",
            "startDate": "start_date",
            "endDate": "end_date",
            "type": "type",
            "status": "status",
            "reason": "reason",
            "approvedBy": "approved_by",
        }
        kwargs = {}
        for json_key, attr_name in mapping.items():
            if json_key in data:
                kwargs[attr_name] = data[json_key]
        return cls(**kwargs)


@dataclass
class Department:
    id: Optional[int] = None
    name: Optional[str] = None
    description: Optional[str] = None

    def to_dict(self) -> dict:
        return {k: v for k, v in self.__dict__.items() if v is not None}

    @classmethod
    def from_dict(cls, data: dict) -> "Department":
        return cls(
            id=data.get("id"),
            name=data.get("name"),
            description=data.get("description"),
        )


# ============================================================================
# ГЕНЕРАТОР ТЕСТОВЫХ ДАННЫХ
# ============================================================================

class DataGenerator:
    @staticmethod
    def first_name() -> str:
        return faker.first_name()

    @staticmethod
    def last_name() -> str:
        return faker.last_name()

    @staticmethod
    def middle_name() -> str:
        return faker.first_name_male() + "ович"

    @staticmethod
    def email() -> str:
        return faker.email()

    @staticmethod
    def phone() -> str:
        return faker.phone_number()

    @staticmethod
    def date(years_back: int = 25) -> str:
        date = faker.date_of_birth(minimum_age=years_back, maximum_age=years_back + 10)
        return date.strftime("%Y-%m-%d")

    @staticmethod
    def hire_date() -> str:
        date = faker.date_between(start_date="-10y", end_date="today")
        return date.strftime("%Y-%m-%d")

    @staticmethod
    def personnel_number() -> str:
        return f"P-{faker.random_number(digits=5)}"

    @staticmethod
    def address() -> str:
        return faker.address()

    @staticmethod
    def education() -> str:
        return faker.random_element([
            "Высшее", "Среднее специальное", "Высшее (магистратура)",
            "Высшее (бакалавриат)", "Среднее профессиональное"
        ])

    @staticmethod
    def specialty() -> str:
        return faker.random_element([
            "Программная инженерия", "Экономика", "Педагогика",
            "Менеджмент", "Информационные технологии", "Бухгалтерский учет"
        ])

    @staticmethod
    def experience() -> str:
        return f"{faker.random_int(min=1, max=25)} лет"

    @staticmethod
    def employee(department_id: int = 1, position_id: int = 1, is_active: bool = True) -> Employee:
        return Employee(
            first_name=DataGenerator.first_name(),
            last_name=DataGenerator.last_name(),
            middle_name=DataGenerator.middle_name(),
            department_id=department_id,
            position_id=position_id,
            email=DataGenerator.email(),
            phone=DataGenerator.phone(),
            hire_date=DataGenerator.hire_date(),
            is_active=is_active,
            personnel_number=DataGenerator.personnel_number(),
            birth_date=DataGenerator.date(),
            education=DataGenerator.education(),
            specialty=DataGenerator.specialty(),
            experience=DataGenerator.experience(),
            address=DataGenerator.address(),
        )

    @staticmethod
    def vacation(employee_id: int, start_date: Optional[str] = None,
                 end_date: Optional[str] = None, vacation_type: str = "annual") -> Vacation:
        if start_date is None:
            start_date = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
        if end_date is None:
            end_date = (datetime.now() + timedelta(days=44)).strftime("%Y-%m-%d")
        return Vacation(
            employee_id=employee_id,
            start_date=start_date,
            end_date=end_date,
            type=vacation_type,
            status="pending",
            reason="Ежегодный отпуск",
        )


# ============================================================================
# БАЗОВЫЙ API КЛИЕНТ
# ============================================================================

class BaseAPI:
    def __init__(self):
        self.base_url = config.BASE_URL
        self.api_prefix = config.API_PREFIX
        self.timeout = config.REQUEST_TIMEOUT
        self._token: Optional[str] = None

    @property
    def token(self) -> Optional[str]:
        return self._token

    @token.setter
    def token(self, value: str):
        self._token = value

    def _headers(self, include_auth: bool = True) -> Dict[str, str]:
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        if include_auth and self._token:
            headers["Authorization"] = f"Bearer {self._token}"
        return headers

    def _request(self, method: str, endpoint: str, data: Optional[Dict] = None,
                 params: Optional[Dict] = None, include_auth: bool = True) -> requests.Response:
        url = f"{self.base_url}{self.api_prefix}{endpoint}"
        response = requests.request(
            method=method,
            url=url,
            headers=self._headers(include_auth),
            json=data,
            params=params,
            timeout=self.timeout,
        )
        return response


# ============================================================================
# API КЛИЕНТЫ
# ============================================================================

class AuthAPI(BaseAPI):
    def login(self, username: str, password: str) -> AuthResponse:
        response = self._request(
            method="POST",
            endpoint="/auth/login",
            data={"username": username, "password": password},
            include_auth=False,
        )
        response.raise_for_status()
        auth_response = AuthResponse.from_dict(response.json())
        self.token = auth_response.access_token
        return auth_response

    def get_current_user(self, token: Optional[str] = None) -> dict:
        if token:
            self.token = token
        response = self._request(method="GET", endpoint="/auth/me")
        response.raise_for_status()
        return response.json()

    def register(self, username: str, password: str, email: str) -> dict:
        response = self._request(
            method="POST",
            endpoint="/auth/register",
            data={"username": username, "password": password, "email": email},
            include_auth=False,
        )
        response.raise_for_status()
        return response.json()

    def change_password(self, old_password: str, new_password: str,
                        token: Optional[str] = None) -> dict:
        if token:
            self.token = token
        response = self._request(
            method="PUT",
            endpoint="/auth/change-password",
            data={"old_password": old_password, "new_password": new_password},
        )
        response.raise_for_status()
        return response.json()


class EmployeeAPI(BaseAPI):
    def get_all(self, token: Optional[str] = None) -> List[Employee]:
        if token:
            self.token = token
        response = self._request(method="GET", endpoint="/employees")
        response.raise_for_status()
        return [Employee.from_dict(e) for e in response.json()]

    def get_by_id(self, employee_id: int, token: Optional[str] = None) -> Employee:
        if token:
            self.token = token
        response = self._request(method="GET", endpoint=f"/employees/{employee_id}")
        response.raise_for_status()
        return Employee.from_dict(response.json())

    def create(self, employee: Employee, token: Optional[str] = None) -> Employee:
        if token:
            self.token = token
        response = self._request(
            method="POST",
            endpoint="/employees",
            data=employee.to_dict(),
        )
        response.raise_for_status()
        return Employee.from_dict(response.json())

    def update(self, employee_id: int, employee: Employee,
               token: Optional[str] = None) -> Employee:
        if token:
            self.token = token
        response = self._request(
            method="PUT",
            endpoint=f"/employees/{employee_id}",
            data=employee.to_dict(),
        )
        response.raise_for_status()
        return Employee.from_dict(response.json())

    def delete(self, employee_id: int, token: Optional[str] = None) -> dict:
        if token:
            self.token = token
        response = self._request(method="DELETE", endpoint=f"/employees/{employee_id}")
        response.raise_for_status()
        return response.json()

    def get_history(self, employee_id: int, token: Optional[str] = None) -> List[dict]:
        if token:
            self.token = token
        response = self._request(method="GET", endpoint=f"/employees/{employee_id}/history")
        response.raise_for_status()
        return response.json()

    def search(self, query: str, token: Optional[str] = None) -> List[Employee]:
        if token:
            self.token = token
        response = self._request(
            method="GET",
            endpoint="/employees",
            params={"search": query},
        )
        response.raise_for_status()
        return [Employee.from_dict(e) for e in response.json()]

    def filter_by_department(self, department_id: int,
                             token: Optional[str] = None) -> List[Employee]:
        if token:
            self.token = token
        response = self._request(
            method="GET",
            endpoint="/employees",
            params={"department_id": department_id},
        )
        response.raise_for_status()
        return [Employee.from_dict(e) for e in response.json()]


class VacationAPI(BaseAPI):
    def get_all(self, token: Optional[str] = None) -> List[Vacation]:
        if token:
            self.token = token
        response = self._request(method="GET", endpoint="/vacations")
        response.raise_for_status()
        return [Vacation.from_dict(v) for v in response.json()]

    def get_by_id(self, vacation_id: int, token: Optional[str] = None) -> Vacation:
        if token:
            self.token = token
        response = self._request(method="GET", endpoint=f"/vacations/{vacation_id}")
        response.raise_for_status()
        return Vacation.from_dict(response.json())

    def create(self, vacation: Vacation, token: Optional[str] = None) -> Vacation:
        if token:
            self.token = token
        response = self._request(
            method="POST",
            endpoint="/vacations",
            data=vacation.to_dict(),
        )
        response.raise_for_status()
        return Vacation.from_dict(response.json())

    def approve(self, vacation_id: int, token: Optional[str] = None) -> Vacation:
        if token:
            self.token = token
        response = self._request(
            method="PATCH",
            endpoint=f"/vacations/{vacation_id}/approve",
        )
        response.raise_for_status()
        return Vacation.from_dict(response.json())

    def reject(self, vacation_id: int, token: Optional[str] = None) -> Vacation:
        if token:
            self.token = token
        response = self._request(
            method="PATCH",
            endpoint=f"/vacations/{vacation_id}/reject",
        )
        response.raise_for_status()
        return Vacation.from_dict(response.json())

    def delete(self, vacation_id: int, token: Optional[str] = None) -> dict:
        if token:
            self.token = token
        response = self._request(method="DELETE", endpoint=f"/vacations/{vacation_id}")
        response.raise_for_status()
        return response.json()


class DepartmentAPI(BaseAPI):
    def get_all(self, token: Optional[str] = None) -> List[Department]:
        if token:
            self.token = token
        response = self._request(method="GET", endpoint="/departments")
        response.raise_for_status()
        return [Department.from_dict(d) for d in response.json()]

    def get_by_id(self, department_id: int, token: Optional[str] = None) -> Department:
        if token:
            self.token = token
        response = self._request(method="GET", endpoint=f"/departments/{department_id}")
        response.raise_for_status()
        return Department.from_dict(response.json())

    def create(self, department: Department, token: Optional[str] = None) -> Department:
        if token:
            self.token = token
        response = self._request(
            method="POST",
            endpoint="/departments",
            data=department.to_dict(),
        )
        response.raise_for_status()
        return Department.from_dict(response.json())

    def update(self, department_id: int, department: Department,
               token: Optional[str] = None) -> Department:
        if token:
            self.token = token
        response = self._request(
            method="PUT",
            endpoint=f"/departments/{department_id}",
            data=department.to_dict(),
        )
        response.raise_for_status()
        return Department.from_dict(response.json())

    def delete(self, department_id: int, token: Optional[str] = None) -> dict:
        if token:
            self.token = token
        response = self._request(method="DELETE", endpoint=f"/departments/{department_id}")
        response.raise_for_status()
        return response.json()


# ============================================================================
# FIXTURES ДЛЯ ТЕСТОВ
# ============================================================================

# Глобальные экземпляры API
_auth_api = AuthAPI()
_employee_api = EmployeeAPI()
_vacation_api = VacationAPI()
_department_api = DepartmentAPI()

# Кэш для токенов
_token_cache = {}


def get_token(role: str) -> str:
    """Получение токена для роли"""
    if role in _token_cache:
        return _token_cache[role]

    creds = {
        "admin": (config.ADMIN_USERNAME, config.ADMIN_PASSWORD),
        "hr": (config.HR_USERNAME, config.HR_PASSWORD),
        "manager": (config.MANAGER_USERNAME, config.MANAGER_PASSWORD),
        "employee": (config.EMPLOYEE_USERNAME, config.EMPLOYEE_PASSWORD),
    }

    username, password = creds.get(role, (None, None))
    if not username:
        raise ValueError(f"Unknown role: {role}")

    response = _auth_api.login(username, password)
    _token_cache[role] = response.access_token
    return response.access_token


def create_test_employee() -> Employee:
    """Создание тестового сотрудника"""
    token = get_token("hr")
    employee = DataGenerator.employee(department_id=1, position_id=1)
    created = _employee_api.create(employee, token=token)
    return created


def delete_test_employee(employee_id: int):
    """Удаление тестового сотрудника"""
    try:
        token = get_token("hr")
        _employee_api.delete(employee_id, token=token)
    except Exception:
        pass


def create_test_vacation(employee_id: int) -> Vacation:
    """Создание тестовой заявки на отпуск"""
    token = get_token("employee")
    vacation = DataGenerator.vacation(employee_id, vacation_type="annual")
    created = _vacation_api.create(vacation, token=token)
    return created


def delete_test_vacation(vacation_id: int):
    """Удаление тестовой заявки на отпуск"""
    try:
        token = get_token("hr")
        _vacation_api.delete(vacation_id, token=token)
    except Exception:
        pass


# ============================================================================
# ТЕСТЫ
# ============================================================================

import pytest


# ---------- ТЕСТЫ АУТЕНТИФИКАЦИИ ----------

class TestAuth:
    """Тесты аутентификации"""

    def test_successful_login(self):
        """Успешный вход в систему"""
        response = _auth_api.login(config.ADMIN_USERNAME, config.ADMIN_PASSWORD)

        assert response.access_token is not None
        assert len(response.access_token) > 0
        assert response.user.username == config.ADMIN_USERNAME
        assert response.user.role == "admin"

    def test_failed_login_wrong_password(self):
        """Вход с неверным паролем"""
        with pytest.raises(Exception) as exc:
            _auth_api.login(config.ADMIN_USERNAME, "wrong_password")
        assert exc.value.response.status_code == 401

    def test_failed_login_wrong_username(self):
        """Вход с неверным логином"""
        with pytest.raises(Exception) as exc:
            _auth_api.login("wrong_user", config.ADMIN_PASSWORD)
        assert exc.value.response.status_code == 401

    def test_register_new_user(self):
        """Регистрация нового пользователя"""
        username = f"test_user_{int(time.time())}"
        password = "Test@12345"
        email = f"{username}@test.com"

        response = _auth_api.register(username, password, email)

        assert "id" in response
        assert response["id"] is not None

        # Проверяем, что можно войти
        auth_response = _auth_api.login(username, password)
        assert auth_response.access_token is not None

    def test_register_duplicate_username(self):
        """Регистрация с уже существующим логином"""
        username = f"test_user_{int(time.time())}"
        password = "Test@12345"
        email = f"{username}@test.com"

        _auth_api.register(username, password, email)

        with pytest.raises(Exception) as exc:
            _auth_api.register(username, "different", email)
        assert exc.value.response.status_code == 400

    def test_get_current_user(self):
        """Получение текущего пользователя"""
        token = get_token("admin")
        user_data = _auth_api.get_current_user(token=token)

        assert user_data["username"] == config.ADMIN_USERNAME
        assert user_data["role"] == "admin"

    def test_get_current_user_invalid_token(self):
        """Получение пользователя с невалидным токеном"""
        with pytest.raises(Exception) as exc:
            _auth_api.get_current_user(token="invalid_token")
        assert exc.value.response.status_code == 401

    def test_change_password(self):
        """Смена пароля"""
        token = get_token("admin")
        new_password = "NewPass@12345"

        # Смена пароля
        response = _auth_api.change_password(
            old_password=config.ADMIN_PASSWORD,
            new_password=new_password,
            token=token,
        )
        assert "message" in response

        # Проверяем вход с новым паролем
        auth_response = _auth_api.login(config.ADMIN_USERNAME, new_password)
        assert auth_response.access_token is not None

        # Восстанавливаем старый пароль
        _auth_api.change_password(
            old_password=new_password,
            new_password=config.ADMIN_PASSWORD,
            token=auth_response.access_token,
        )

    def test_change_password_wrong_old(self):
        """Смена пароля с неверным старым паролем"""
        token = get_token("admin")

        with pytest.raises(Exception) as exc:
            _auth_api.change_password(
                old_password="wrong_old",
                new_password="NewPass@12345",
                token=token,
            )
        assert exc.value.response.status_code == 400


# ---------- ТЕСТЫ СОТРУДНИКОВ ----------

class TestEmployees:
    """Тесты для сотрудников"""

    def test_create_employee(self):
        """Создание сотрудника"""
        token = get_token("hr")
        employee = DataGenerator.employee(department_id=1, position_id=1)

        created = _employee_api.create(employee, token=token)

        assert created.id is not None
        assert created.first_name == employee.first_name
        assert created.last_name == employee.last_name
        assert created.email == employee.email
        assert created.is_active is True

        # Очистка
        delete_test_employee(created.id)

    def test_create_employee_without_auth(self):
        """Создание сотрудника без аутентификации"""
        employee = DataGenerator.employee(department_id=1, position_id=1)

        with pytest.raises(Exception) as exc:
            _employee_api.create(employee, token=None)
        assert exc.value.response.status_code == 401

    def test_get_all_employees(self):
        """Получение списка сотрудников"""
        token = get_token("hr")
        employees = _employee_api.get_all(token=token)

        assert isinstance(employees, list)
        assert len(employees) > 0
        assert all(isinstance(e, Employee) for e in employees)

    def test_get_employee_by_id(self):
        """Получение сотрудника по ID"""
        token = get_token("hr")
        created = create_test_employee()

        employee = _employee_api.get_by_id(created.id, token=token)

        assert employee.id == created.id
        assert employee.first_name == created.first_name
        assert employee.last_name == created.last_name

        delete_test_employee(created.id)

    def test_get_non_existent_employee(self):
        """Получение несуществующего сотрудника"""
        token = get_token("hr")

        with pytest.raises(Exception) as exc:
            _employee_api.get_by_id(999999, token=token)
        assert exc.value.response.status_code == 404

    def test_update_employee(self):
        """Обновление сотрудника"""
        token = get_token("hr")
        created = create_test_employee()

        created.first_name = f"Updated_{DataGenerator.first_name()}"
        created.last_name = f"Updated_{DataGenerator.last_name()}"
        created.phone = DataGenerator.phone()

        updated = _employee_api.update(created.id, created, token=token)

        assert updated.id == created.id
        assert "Updated_" in updated.first_name
        assert "Updated_" in updated.last_name

        delete_test_employee(created.id)

    def test_search_employee(self):
        """Поиск сотрудника"""
        token = get_token("hr")
        created = create_test_employee()

        results = _employee_api.search(created.last_name, token=token)

        assert len(results) > 0
        found = any(e.id == created.id for e in results)
        assert found is True

        delete_test_employee(created.id)

    def test_filter_by_department(self):
        """Фильтрация по отделу"""
        token = get_token("hr")
        department_id = 1

        employees = _employee_api.filter_by_department(department_id, token=token)

        assert isinstance(employees, list)
        for emp in employees:
            assert emp.department_id == department_id

    def test_deactivate_employee(self):
        """Деактивация сотрудника (увольнение)"""
        token = get_token("hr")
        created = create_test_employee()

        _employee_api.delete(created.id, token=token)

        deactivated = _employee_api.get_by_id(created.id, token=token)
        assert deactivated.is_active is False

    def test_get_employee_history(self):
        """Получение истории изменений"""
        token = get_token("hr")
        created = create_test_employee()

        history = _employee_api.get_history(created.id, token=token)

        assert isinstance(history, list)
        # При создании должна быть хотя бы одна запись
        assert len(history) >= 1

        delete_test_employee(created.id)


# ---------- ТЕСТЫ ОТПУСКОВ ----------

class TestVacations:
    """Тесты для отпусков"""

    def test_create_vacation(self):
        """Создание заявки на отпуск"""
        employee_token = get_token("employee")
        employee = create_test_employee()

        vacation = DataGenerator.vacation(employee.id, vacation_type="annual")
        created = _vacation_api.create(vacation, token=employee_token)

        assert created.id is not None
        assert created.employee_id == employee.id
        assert created.status == "pending"
        assert created.type == "annual"

        delete_test_vacation(created.id)
        delete_test_employee(employee.id)

    def test_get_all_vacations(self):
        """Получение списка заявок"""
        token = get_token("hr")
        employee = create_test_employee()
        vacation = create_test_vacation(employee.id)

        vacations = _vacation_api.get_all(token=token)

        assert isinstance(vacations, list)
        assert len(vacations) > 0

        found = any(v.id == vacation.id for v in vacations)
        assert found is True

        delete_test_vacation(vacation.id)
        delete_test_employee(employee.id)

    def test_get_vacation_by_id(self):
        """Получение заявки по ID"""
        token = get_token("hr")
        employee = create_test_employee()
        vacation = create_test_vacation(employee.id)

        found = _vacation_api.get_by_id(vacation.id, token=token)

        assert found.id == vacation.id
        assert found.employee_id == employee.id
        assert found.status == "pending"

        delete_test_vacation(vacation.id)
        delete_test_employee(employee.id)

    def test_approve_vacation(self):
        """Утверждение заявки на отпуск"""
        manager_token = get_token("manager")
        employee = create_test_employee()
        vacation = create_test_vacation(employee.id)

        approved = _vacation_api.approve(vacation.id, token=manager_token)

        assert approved.id == vacation.id
        assert approved.status == "approved"
        assert approved.approved_by is not None

        delete_test_vacation(vacation.id)
        delete_test_employee(employee.id)

    def test_reject_vacation(self):
        """Отклонение заявки на отпуск"""
        manager_token = get_token("manager")
        employee_token = get_token("employee")
        employee = create_test_employee()

        vacation = DataGenerator.vacation(employee.id, vacation_type="annual")
        created = _vacation_api.create(vacation, token=employee_token)

        rejected = _vacation_api.reject(created.id, token=manager_token)

        assert rejected.id == created.id
        assert rejected.status == "rejected"

        delete_test_vacation(created.id)
        delete_test_employee(employee.id)

    def test_approve_already_rejected(self):
        """Утверждение уже отклонённой заявки"""
        manager_token = get_token("manager")
        employee_token = get_token("employee")
        employee = create_test_employee()

        vacation = DataGenerator.vacation(employee.id, vacation_type="annual")
        created = _vacation_api.create(vacation, token=employee_token)

        _vacation_api.reject(created.id, token=manager_token)

        with pytest.raises(Exception) as exc:
            _vacation_api.approve(created.id, token=manager_token)
        assert exc.value.response.status_code == 400

        delete_test_vacation(created.id)
        delete_test_employee(employee.id)

    def test_create_vacation_exceeding_balance(self):
        """Создание заявки с превышением остатка дней"""
        employee_token = get_token("employee")
        employee = create_test_employee()

        long_vacation = DataGenerator.vacation(
            employee_id=employee.id,
            start_date=(datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d"),
            end_date=(datetime.now() + timedelta(days=120)).strftime("%Y-%m-%d"),
            vacation_type="annual",
        )

        with pytest.raises(Exception) as exc:
            _vacation_api.create(long_vacation, token=employee_token)
        assert exc.value.response.status_code == 400

        delete_test_employee(employee.id)

    def test_delete_vacation(self):
        """Удаление заявки на отпуск"""
        hr_token = get_token("hr")
        employee_token = get_token("employee")
        employee = create_test_employee()

        vacation = DataGenerator.vacation(employee.id, vacation_type="annual")
        created = _vacation_api.create(vacation, token=employee_token)

        response = _vacation_api.delete(created.id, token=hr_token)
        assert "message" in response

        with pytest.raises(Exception) as exc:
            _vacation_api.get_by_id(created.id, token=hr_token)
        assert exc.value.response.status_code == 404

        delete_test_employee(employee.id)


# ---------- ТЕСТЫ БЕЗОПАСНОСТИ ----------

class TestSecurity:
    """Тесты безопасности и разграничения доступа"""

    def test_access_without_token(self):
        """Доступ без токена"""
        with pytest.raises(Exception) as exc:
            _employee_api.get_all(token=None)
        assert exc.value.response.status_code == 401

    def test_access_with_invalid_token(self):
        """Доступ с невалидным токеном"""
        with pytest.raises(Exception) as exc:
            _employee_api.get_by_id(1, token="invalid_token")
        assert exc.value.response.status_code == 401

    def test_employee_cannot_delete_employee(self):
        """Сотрудник не может удалять других сотрудников"""
        employee_token = get_token("employee")
        employee = create_test_employee()

        with pytest.raises(Exception) as exc:
            _employee_api.delete(employee.id, token=employee_token)
        assert exc.value.response.status_code == 403

        # Проверяем, что сотрудник не удалён
        emp = _employee_api.get_by_id(employee.id, token=get_token("hr"))
        assert emp.is_active is True

        delete_test_employee(employee.id)

    def test_employee_cannot_create_employee(self):
        """Сотрудник не может создавать других сотрудников"""
        employee_token = get_token("employee")
        new_employee = DataGenerator.employee(department_id=1, position_id=1)

        with pytest.raises(Exception) as exc:
            _employee_api.create(new_employee, token=employee_token)
        assert exc.value.response.status_code == 403

    def test_manager_cannot_delete_employee(self):
        """Руководитель не может удалять сотрудников"""
        manager_token = get_token("manager")
        employee = create_test_employee()

        with pytest.raises(Exception) as exc:
            _employee_api.delete(employee.id, token=manager_token)
        assert exc.value.response.status_code == 403

        delete_test_employee(employee.id)

    def test_manager_can_view_employees(self):
        """Руководитель может просматривать сотрудников"""
        manager_token = get_token("manager")
        employee = create_test_employee()

        employees = _employee_api.get_all(token=manager_token)
        assert len(employees) > 0

        emp = _employee_api.get_by_id(employee.id, token=manager_token)
        assert emp.id == employee.id

        delete_test_employee(employee.id)

    def test_hr_can_deactivate_employee(self):
        """HR может деактивировать сотрудника"""
        hr_token = get_token("hr")
        employee = create_test_employee()

        _employee_api.delete(employee.id, token=hr_token)

        deactivated = _employee_api.get_by_id(employee.id, token=hr_token)
        assert deactivated.is_active is False

    def test_admin_has_full_access(self):
        """Администратор имеет полный доступ"""
        admin_token = get_token("admin")

        # Может просматривать всех сотрудников
        employees = _employee_api.get_all(token=admin_token)
        assert len(employees) > 0

        # Может создавать
        employee = DataGenerator.employee(department_id=1, position_id=1)
        created = _employee_api.create(employee, token=admin_token)
        assert created.id is not None

        # Может деактивировать
        _employee_api.delete(created.id, token=admin_token)

    def test_hr_can_view_all_vacations(self):
        """HR может просматривать все заявки на отпуск"""
        hr_token = get_token("hr")
        employee = create_test_employee()
        vacation = create_test_vacation(employee.id)

        vacations = _vacation_api.get_all(token=hr_token)
        assert len(vacations) > 0

        found = _vacation_api.get_by_id(vacation.id, token=hr_token)
        assert found.id == vacation.id

        delete_test_vacation(vacation.id)
        delete_test_employee(employee.id)


# ============================================================================
# ЗАПУСК ТЕСТОВ
# ============================================================================

if __name__ == "__main__":
    # Запуск с pytest
    pytest.main([__file__, "-v", "--tb=short"])