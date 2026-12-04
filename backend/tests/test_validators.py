"""Модульные тесты функций проверки данных (validators.py). База не нужна."""
import unittest

from validators import (clean, clean_phone, to_int, to_price, validate_client, validate_order,
                        validate_registration, validate_service)


class CleanTest(unittest.TestCase):
    def test_clean_strips_spaces(self):
        self.assertEqual(clean('  Иванов  '), 'Иванов')

    def test_clean_not_string(self):
        self.assertEqual(clean(None), '')
        self.assertEqual(clean(123), '')

    def test_clean_phone(self):
        self.assertEqual(clean_phone('+7 (916) 123-45-01'), '+79161234501')

    def test_to_int(self):
        self.assertEqual(to_int('5'), 5)
        self.assertIsNone(to_int('abc'))
        self.assertIsNone(to_int(None))

    def test_to_price(self):
        self.assertEqual(to_price('1500,555'), 1500.56)
        self.assertEqual(to_price(300), 300)
        self.assertIsNone(to_price('сто'))
        self.assertIsNone(to_price('nan'))
        self.assertIsNone(to_price('inf'))


class RegistrationTest(unittest.TestCase):
    def setUp(self):
        self.data = {'full_name': 'Иванов Иван', 'email': 'ivanov@example.com', 'password': 'secret1'}

    def test_valid(self):
        self.assertIsNone(validate_registration(self.data))

    def test_empty_name(self):
        self.data['full_name'] = '   '
        self.assertEqual(validate_registration(self.data), 'Укажите ФИО')

    def test_bad_email(self):
        self.data['email'] = 'ivanov.example.com'
        self.assertEqual(validate_registration(self.data), 'Некорректный email')

    def test_short_password(self):
        self.data['password'] = '123'
        self.assertIsNotNone(validate_registration(self.data))

    def test_long_name(self):
        self.data['full_name'] = 'а' * 101
        self.assertIsNotNone(validate_registration(self.data))


class ClientTest(unittest.TestCase):
    def test_valid(self):
        self.assertIsNone(validate_client({'full_name': 'Сидоров', 'phone': '+7 (900) 111-22-33'}))

    def test_email_optional(self):
        self.assertIsNone(validate_client({'full_name': 'Сидоров', 'phone': '89001112233', 'email': ''}))

    def test_bad_phone(self):
        self.assertIsNotNone(validate_client({'full_name': 'Сидоров', 'phone': '12-3'}))
        self.assertIsNotNone(validate_client({'full_name': 'Сидоров', 'phone': 'телефон'}))

    def test_bad_email(self):
        self.assertEqual(validate_client({'full_name': 'Сидоров', 'phone': '89001112233', 'email': 'abc'}),
                         'Некорректный email')


class OrderTest(unittest.TestCase):
    def setUp(self):
        self.data = {'client_id': 1, 'device_type_id': '2', 'master_id': '',
                     'device_model': 'iPhone 12', 'problem': 'Не заряжается'}

    def test_valid(self):
        self.assertIsNone(validate_order(self.data))

    def test_no_client(self):
        self.data['client_id'] = ''
        self.assertEqual(validate_order(self.data), 'Выберите клиента')

    def test_bad_master(self):
        self.data['master_id'] = 'abc'
        self.assertEqual(validate_order(self.data), 'Некорректный мастер')

    def test_empty_problem(self):
        self.data['problem'] = ' '
        self.assertEqual(validate_order(self.data), 'Опишите неисправность')

    def test_status(self):
        self.data['status'] = 'готов'
        self.assertIsNone(validate_order(self.data))
        self.data['status'] = 'потерян'
        self.assertEqual(validate_order(self.data), 'Некорректный статус')


class ServiceTest(unittest.TestCase):
    def test_valid(self):
        self.assertIsNone(validate_service({'name': 'Замена экрана', 'price': '4500'}))

    def test_empty_name(self):
        self.assertIsNotNone(validate_service({'name': '', 'price': 100}))

    def test_bad_price(self):
        for price in ('-1', '10000000', 'abc', 'nan', None):
            with self.subTest(price=price):
                self.assertIsNotNone(validate_service({'name': 'Услуга', 'price': price}))


if __name__ == '__main__':
    unittest.main()
