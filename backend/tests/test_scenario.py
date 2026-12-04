"""Сквозной сценарий работы сервисного центра через API.

Сотрудник входит, регистрирует клиента, принимает устройство в ремонт, добавляет
услугу и проводит заказ по статусам до выдачи. Администратор удаляет заказ и клиента.
"""
import unittest

from tests.helpers import ADMIN, EMPLOYEE, ApiClient, reset_test_db


def setUpModule():
    reset_test_db()


class RepairScenarioTest(unittest.TestCase):
    def test_full_scenario(self):
        # 1. вход сотрудника
        employee = ApiClient()
        self.assertEqual(employee.login(EMPLOYEE).status_code, 200)

        # 2. новый клиент
        response = employee.post('/api/clients', {'full_name': 'Орлов Павел', 'phone': '+79005553311'})
        self.assertEqual(response.status_code, 201)
        client_id = response.get_json()['id']

        # 3. приём устройства в ремонт
        response = employee.post('/api/orders', {
            'client_id': client_id, 'device_type_id': 2, 'master_id': 3,
            'device_model': 'Lenovo IdeaPad 5', 'problem': 'Не включается',
        })
        self.assertEqual(response.status_code, 201)
        order_id = response.get_json()['id']

        # заказ находится поиском по телефону клиента
        items = employee.get('/api/orders?search=79005553311').get_json()['items']
        self.assertEqual([order['id'] for order in items], [order_id])

        # 4. услуга в заказе
        response = employee.post(f'/api/orders/{order_id}/services', {'service_id': 3, 'quantity': 1})
        self.assertEqual(response.status_code, 201)

        # 5. заказ проходит все статусы до выдачи
        for status in ('диагностика', 'в ремонте', 'готов', 'выдан'):
            response = employee.put(f'/api/orders/{order_id}/status', {'status': status})
            self.assertEqual(response.get_json()['status'], status)

        order = employee.get(f'/api/orders/{order_id}').get_json()
        self.assertEqual(order['status'], 'выдан')
        self.assertEqual(order['client_name'], 'Орлов Павел')
        self.assertEqual(len(order['services']), 1)

        # 6. сотрудник удалить заказ не может
        self.assertEqual(employee.delete(f'/api/orders/{order_id}').status_code, 403)

        # 7. администратор удаляет заказ, затем клиента
        admin = ApiClient()
        admin.login(ADMIN)
        self.assertEqual(admin.delete(f'/api/clients/{client_id}').status_code, 409)
        self.assertEqual(admin.delete(f'/api/orders/{order_id}').status_code, 200)
        self.assertEqual(admin.delete(f'/api/clients/{client_id}').status_code, 200)
        self.assertEqual(employee.get(f'/api/orders/{order_id}').status_code, 404)


if __name__ == '__main__':
    unittest.main()
