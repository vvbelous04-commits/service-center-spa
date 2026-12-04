"""Интеграционные тесты REST API с тестовой базой данных.

Проверяются вход, права ролей (401 и 403), CSRF-защита, проверка данных (400),
конфликты (409) и основные операции с клиентами, заказами, услугами и сотрудниками.
"""
import unittest

from tests.helpers import ADMIN, EMPLOYEE, INACTIVE, ApiClient, reset_test_db


def setUpModule():
    reset_test_db()


class AuthTest(unittest.TestCase):
    def test_guest(self):
        data = ApiClient().get('/api/auth/me').get_json()
        self.assertIsNone(data['user'])
        self.assertTrue(data['csrf_token'])

    def test_login_ok(self):
        api = ApiClient()
        response = api.login(ADMIN)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()['user']['role'], 'admin')
        self.assertNotIn('password_hash', response.get_json()['user'])

    def test_login_wrong_password(self):
        self.assertEqual(ApiClient().login((ADMIN[0], 'wrong')).status_code, 401)

    def test_login_inactive(self):
        self.assertEqual(ApiClient().login(INACTIVE).status_code, 403)

    def test_register_and_duplicate(self):
        api = ApiClient()
        data = {'full_name': 'Новый Сотрудник', 'email': 'new@example.com', 'password': 'pass123'}
        response = api.post('/api/auth/register', data)
        self.assertEqual(response.status_code, 201)
        self.assertFalse(response.get_json()['user']['is_active'])
        # войти до активации нельзя
        self.assertEqual(api.login(('new@example.com', 'pass123')).status_code, 403)
        # повторная регистрация с тем же email
        self.assertEqual(api.post('/api/auth/register', data).status_code, 409)

    def test_register_bad_data(self):
        response = ApiClient().post('/api/auth/register', {'full_name': '', 'email': 'x', 'password': '1'})
        self.assertEqual(response.status_code, 400)

    def test_logout(self):
        api = ApiClient()
        api.login(EMPLOYEE)
        api.csrf = api.post('/api/auth/logout').get_json()['csrf_token']
        self.assertEqual(api.get('/api/clients').status_code, 401)


class CsrfTest(unittest.TestCase):
    def test_without_token(self):
        api = ApiClient()
        api.login(EMPLOYEE)
        api.csrf = ''
        self.assertEqual(api.post('/api/clients', {'full_name': 'А', 'phone': '123456'}).status_code, 403)

    def test_wrong_token(self):
        api = ApiClient()
        api.login(EMPLOYEE)
        api.csrf = 'fake-token'
        self.assertEqual(api.post('/api/clients', {'full_name': 'А', 'phone': '123456'}).status_code, 403)


class RolesTest(unittest.TestCase):
    """Гость получает 401, сотрудник — 403 на действиях администратора."""

    def test_guest_gets_401(self):
        api = ApiClient()
        for url in ('/api/clients', '/api/orders', '/api/orders/1', '/api/services',
                    '/api/reference', '/api/users'):
            with self.subTest(url=url):
                self.assertEqual(api.get(url).status_code, 401)

    def test_employee_gets_403(self):
        api = ApiClient()
        api.login(EMPLOYEE)
        self.assertEqual(api.get('/api/users').status_code, 403)
        self.assertEqual(api.put('/api/users/4/active', {'is_active': True}).status_code, 403)
        self.assertEqual(api.post('/api/services', {'name': 'Услуга', 'price': 100}).status_code, 403)
        self.assertEqual(api.delete('/api/orders/1').status_code, 403)
        self.assertEqual(api.delete('/api/clients/1').status_code, 403)

    def test_employee_allowed(self):
        api = ApiClient()
        api.login(EMPLOYEE)
        for url in ('/api/clients', '/api/orders', '/api/services', '/api/reference'):
            with self.subTest(url=url):
                self.assertEqual(api.get(url).status_code, 200)


class ClientsTest(unittest.TestCase):
    def setUp(self):
        self.api = ApiClient()
        self.api.login(EMPLOYEE)

    def test_list_and_pagination(self):
        # в тестовых данных 15 клиентов, другие тесты могут добавить ещё
        data = self.api.get('/api/clients?page=1').get_json()
        self.assertGreaterEqual(data['total'], 15)
        self.assertEqual(len(data['items']), 10)
        self.assertEqual(data['pages'], (data['total'] + 9) // 10)
        last = self.api.get(f'/api/clients?page={data["pages"]}').get_json()
        self.assertEqual(len(last['items']), data['total'] - (data['pages'] - 1) * 10)

    def test_search(self):
        items = self.api.get('/api/clients?search=Кузнецова').get_json()['items']
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]['phone'], '+79161234502')

    def test_create_update(self):
        response = self.api.post('/api/clients', {'full_name': 'Тестов Тест', 'phone': '+7 (999) 000-11-22'})
        self.assertEqual(response.status_code, 201)
        client = response.get_json()
        self.assertEqual(client['phone'], '+79990001122')

        response = self.api.put(f'/api/clients/{client["id"]}',
                                {'full_name': 'Тестов Тест Тестович', 'phone': '+79990001122'})
        self.assertEqual(response.get_json()['full_name'], 'Тестов Тест Тестович')

    def test_duplicate_phone(self):
        response = self.api.post('/api/clients', {'full_name': 'Двойник', 'phone': '+79161234501'})
        self.assertEqual(response.status_code, 409)

    def test_bad_data(self):
        self.assertEqual(self.api.post('/api/clients', {'full_name': '', 'phone': '1'}).status_code, 400)

    def test_not_found(self):
        self.assertEqual(self.api.get('/api/clients/9999').status_code, 404)

    def test_delete_with_orders(self):
        admin = ApiClient()
        admin.login(ADMIN)
        self.assertEqual(admin.delete('/api/clients/1').status_code, 409)


class OrdersTest(unittest.TestCase):
    def setUp(self):
        self.api = ApiClient()
        self.api.login(EMPLOYEE)
        self.form = {'client_id': 2, 'device_type_id': 1, 'master_id': 2,
                     'device_model': 'Samsung A52', 'problem': 'Разбит экран'}

    def test_list_filters(self):
        data = self.api.get('/api/orders').get_json()
        self.assertGreaterEqual(data['total'], 25)
        items = self.api.get('/api/orders?status=готов').get_json()['items']
        self.assertTrue(all(order['status'] == 'готов' for order in items))
        items = self.api.get('/api/orders?master_id=2').get_json()['items']
        self.assertTrue(all(order['master_id'] == 2 for order in items))

    def test_search_by_number(self):
        items = self.api.get('/api/orders?search=25').get_json()['items']
        self.assertIn(25, [order['id'] for order in items])

    def test_create_always_accepted(self):
        self.form['status'] = 'выдан'
        response = self.api.post('/api/orders', self.form)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.get_json()['status'], 'принят')

    def test_create_bad_refs(self):
        for field, value in (('client_id', 9999), ('device_type_id', 9999), ('master_id', 4)):
            with self.subTest(field=field):
                data = dict(self.form, **{field: value})
                self.assertEqual(self.api.post('/api/orders', data).status_code, 400)

    def test_update_keeps_status(self):
        order = self.api.post('/api/orders', self.form).get_json()
        self.api.put(f'/api/orders/{order["id"]}/status', {'status': 'готов'})
        self.form['problem'] = 'Разбит экран и не работает кнопка'
        updated = self.api.put(f'/api/orders/{order["id"]}', self.form).get_json()
        self.assertEqual(updated['status'], 'готов')
        self.assertEqual(updated['problem'], self.form['problem'])

    def test_bad_status(self):
        self.assertEqual(self.api.put('/api/orders/1/status', {'status': 'потерян'}).status_code, 400)

    def test_order_services(self):
        order = self.api.post('/api/orders', self.form).get_json()
        url = f'/api/orders/{order["id"]}/services'
        response = self.api.post(url, {'service_id': 1, 'quantity': 2})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.get_json()[0]['quantity'], 2)
        self.assertEqual(self.api.post(url, {'service_id': 1}).status_code, 409)
        self.assertEqual(self.api.post(url, {'service_id': 2, 'quantity': 0}).status_code, 400)
        self.assertEqual(self.api.delete(url + '/1').get_json(), [])


class ServicesTest(unittest.TestCase):
    def setUp(self):
        self.api = ApiClient()
        self.api.login(ADMIN)

    def test_create_update_delete(self):
        response = self.api.post('/api/services', {'name': 'Чистка клавиатуры', 'price': '800'})
        self.assertEqual(response.status_code, 201)
        service_id = response.get_json()['id']
        response = self.api.put(f'/api/services/{service_id}', {'name': 'Чистка клавиатуры', 'price': 900})
        self.assertEqual(float(response.get_json()['price']), 900)
        self.assertEqual(self.api.delete(f'/api/services/{service_id}').status_code, 200)

    def test_duplicate_name(self):
        name = self.api.get('/api/services').get_json()[0]['name']
        self.assertEqual(self.api.post('/api/services', {'name': name.upper(), 'price': 1}).status_code, 409)

    def test_delete_used(self):
        self.assertEqual(self.api.delete('/api/services/1').status_code, 409)


class UsersTest(unittest.TestCase):
    def test_activate_and_deactivate(self):
        admin = ApiClient()
        admin.login(ADMIN)
        self.assertEqual(admin.put('/api/users/4/active', {'is_active': True}).status_code, 200)

        employee = ApiClient()
        self.assertEqual(employee.login(INACTIVE).status_code, 200)
        self.assertEqual(employee.get('/api/orders').status_code, 200)

        # после отключения сотрудник сразу теряет доступ
        admin.put('/api/users/4/active', {'is_active': False})
        self.assertEqual(employee.get('/api/orders').status_code, 401)

    def test_cannot_disable_admin(self):
        admin = ApiClient()
        admin.login(ADMIN)
        self.assertEqual(admin.put('/api/users/1/active', {'is_active': False}).status_code, 400)

    def test_bad_value(self):
        admin = ApiClient()
        admin.login(ADMIN)
        self.assertEqual(admin.put('/api/users/2/active', {'is_active': 'да'}).status_code, 400)


if __name__ == '__main__':
    unittest.main()
