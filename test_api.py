import pytest
import os
from api import PetFriends

# класс в для апи
class TestPetFriendsAPI:
    
    TEST_EMAIL = "77778@mail.ru"
    TEST_PASSWORD = "87777"
    INVALID_EMAIL = "123"
    INVALID_PASSWORD = "123"
    TEST_PHOTO = "test_pet.jpg"

    # фикстура выполняется перед каждым м 
    @pytest.fixture(autouse=True)
    def setup(self):
        self.pf = PetFriends()  # создается новый экземпляр API-клиента
        yield
        self.pf.auth_key = None  # ключ авторизации очи-ся

    # 1: получение ключа апи с валидными учетными данными
    def test_get_api1(self):
        response = self.pf.get_api_key(self.TEST_EMAIL, self.TEST_PASSWORD)
        # проверяем, что запрос успешен (статус 200)
        assert response['status'] == 200
        # проверяем, что в ответе есть ключ
        assert 'key' in response['result']

    # 2: попытка получить ключ с невалидным email
    def test_get_api2(self):
        response = self.pf.get_api_key(self.INVALID_EMAIL, self.TEST_PASSWORD)
        # должна быть ошибка 403 (доступ запрещен)
        assert response['status'] == 403

    # 3: попытка получить ключ с невалидным паролем
    def test_get_api3(self):
        response = self.pf.get_api_key(self.TEST_EMAIL, self.INVALID_PASSWORD)
        # должна быть ошибка 403
        assert response['status'] == 403

    # 4: попытка получить ключ с пустыми данными
    def test_get_api4(self):
        response = self.pf.get_api_key("", "")
        # должна быть ошибка 403
        assert response['status'] == 403

    # 5: получение списка всех питомцев
    def test_get_all_pets(self):
        # получаем ключ авторизации
        auth = self.pf.get_api_key(self.TEST_EMAIL, self.TEST_PASSWORD)
        if auth['status'] != 200:
            pytest.skip("Auth failed")  # пропускаем если авторизация не удалась
        
        # получаем список всех питомцев
        response = self.pf.get_pets_list(filter="")
        # проверяем успешность запроса
        assert response['status'] == 200

    # 6: получение списка моих питомцев
    def test_get_my_pets(self):
        auth = self.pf.get_api_key(self.TEST_EMAIL, self.TEST_PASSWORD)
        if auth['status'] != 200:
            pytest.skip("Auth failed")
        
        response = self.pf.get_pets_list(filter="my_pets")
        assert response['status'] == 200

    # 7: добавление нового питомца без фотографии
    def test_add1(self):
        auth = self.pf.get_api_key(self.TEST_EMAIL, self.TEST_PASSWORD)
        if auth['status'] != 200:
            pytest.skip("Auth failed")
        
        response = self.pf.add_new_pet_simple("Фунтик", "Кот", "3")

        assert response['status'] == 200
        # проверяем что в ответе есть id питомца
        assert 'id' in response['result']
        
        # удаляем созданного питомца
        pet_id = response['result']['id']
        self.pf.delete_pet(pet_id)

    # 8: добавление нового питомца с фотографией
    def test_add2(self):
        auth = self.pf.get_api_key(self.TEST_EMAIL, self.TEST_PASSWORD)
        if auth['status'] != 200:
            pytest.skip("Auth failed")
        
        # проверяем существование файла с фото
        if not os.path.exists(self.TEST_PHOTO):
            pytest.skip(f"Photo not found: {self.TEST_PHOTO}")
        
        response = self.pf.add_new_pet("Тихон", "Кот", "8", self.TEST_PHOTO)

        assert response['status'] == 200

        pet_id = response['result']['id']
        self.pf.delete_pet(pet_id)

    # 9: Добавление питомца с пустыми данными
    def test_add3(self):
        auth = self.pf.get_api_key(self.TEST_EMAIL, self.TEST_PASSWORD)
        if auth['status'] != 200:
            pytest.skip("Auth failed")
        
        # пытаемся создать питомца с пустыми полями
        response = self.pf.add_new_pet_simple("", "", "")

        assert response['status'] == 200

        pet_id = response['result']['id']
        self.pf.delete_pet(pet_id)

    # 10: добавление питомца с длинным именем
    def test_add4(self):
        auth = self.pf.get_api_key(self.TEST_EMAIL, self.TEST_PASSWORD)
        if auth['status'] != 200:
            pytest.skip("Auth failed")
        
        long_name = "бобик" * 100
        response = self.pf.add_new_pet_simple(long_name, "Собака", "5")

        assert response['status'] == 200

        pet_id = response['result']['id']
        self.pf.delete_pet(pet_id)

    # 11: добавление питомца с отрицательным возрастом
    def test_add5(self):
        auth = self.pf.get_api_key(self.TEST_EMAIL, self.TEST_PASSWORD)
        if auth['status'] != 200:
            pytest.skip("Auth failed")
        
        response = self.pf.add_new_pet_simple("Тест", "Питомец", "-100")
        assert response['status'] == 200

        pet_id = response['result']['id']
        self.pf.delete_pet(pet_id)

    # 12: добавление питомца с большим возрастом
    def test_add6(self):
        auth = self.pf.get_api_key(self.TEST_EMAIL, self.TEST_PASSWORD)
        if auth['status'] != 200:
            pytest.skip("Auth failed")
        
        response = self.pf.add_new_pet_simple("Долгожитель", "Черепаха", "150")
        assert response['status'] == 200

        pet_id = response['result']['id']
        self.pf.delete_pet(pet_id)

    # 13: Удаление питомца
    def test_delete(self):
        auth = self.pf.get_api_key(self.TEST_EMAIL, self.TEST_PASSWORD)
        if auth['status'] != 200:
            pytest.skip("Auth failed")
        
        # создаем питомца для удаления
        create = self.pf.add_new_pet_simple("Для удаления", "Тест", "1")
        if create['status'] != 200:
            pytest.skip("Create failed")
        
        # получаем id созданного питомца
        pet_id = create['result']['id']
        # удаляем питомца
        delete = self.pf.delete_pet(pet_id)

        assert delete['status'] == 200

    # 14: полное обновление информации о питомце
    def test_update1(self):
        auth = self.pf.get_api_key(self.TEST_EMAIL, self.TEST_PASSWORD)
        if auth['status'] != 200:
            pytest.skip("Auth failed")
        
        # создаем питомца
        create = self.pf.add_new_pet_simple("Старое", "Старый", "1")
        if create['status'] != 200:
            pytest.skip("Create failed")
        
        pet_id = create['result']['id']
        # обновляем все поля питомца
        update = self.pf.update_pet_info(pet_id, "Новое", "Новый", "2")
        assert update['status'] == 200
        
        # удаляем питомца
        self.pf.delete_pet(pet_id)

    # 15: частичное обновление информации
    def test_update2(self):
        auth = self.pf.get_api_key(self.TEST_EMAIL, self.TEST_PASSWORD)
        if auth['status'] != 200:
            pytest.skip("Auth failed")
        
        create = self.pf.add_new_pet_simple("Исходное", "Тип", "1")
        if create['status'] != 200:
            pytest.skip("Create failed")
        
        pet_id = create['result']['id']
        # обновляем только имя
        update = self.pf.update_pet_info(pet_id, name="Изменено")
        assert update['status'] == 200
        
        self.pf.delete_pet(pet_id)

    # 16: попытка обновить несуществующего питомца
    def test_update3(self):
        auth = self.pf.get_api_key(self.TEST_EMAIL, self.TEST_PASSWORD)
        if auth['status'] != 200:
            pytest.skip("Auth failed")
        
        # пытаемся обновить питомца с несуществующим id
        update = self.pf.update_pet_info("none_id", name="Новое")

        assert update['status'] == 400

    # 17: добавление фотографии к существующему питомцу
    def test_addphoto1(self):
        auth = self.pf.get_api_key(self.TEST_EMAIL, self.TEST_PASSWORD)
        if auth['status'] != 200:
            pytest.skip("Auth failed")
        
        if not os.path.exists(self.TEST_PHOTO):
            pytest.skip(f"Photo not found: {self.TEST_PHOTO}")
        
        # создаем питомца без фотографии
        create = self.pf.add_new_pet_simple("Без фото", "Тест", "2")
        if create['status'] != 200:
            pytest.skip("Create failed")
        
        pet_id = create['result']['id']
        # добавляем фотографию к питомцу
        photo = self.pf.add_pet_photo(pet_id, self.TEST_PHOTO)
        assert photo['status'] == 200
        
        self.pf.delete_pet(pet_id)

    # 18: попытка добавить фото к несуществующему питомцу
    def test_addphoto2(self):
        auth = self.pf.get_api_key(self.TEST_EMAIL, self.TEST_PASSWORD)
        if auth['status'] != 200:
            pytest.skip("Auth failed")
        
        if not os.path.exists(self.TEST_PHOTO):
            pytest.skip(f"Photo not found: {self.TEST_PHOTO}")
        
        # пытаемся добавить фото к несуществующему питомцу
        photo = self.pf.add_pet_photo("none_id", self.TEST_PHOTO)
        assert photo['status'] != 200

    # 19: попытка получить список питомцев без авторизации
    def test_getp(self):
        # не авторизуемся, сразу пытаемся получить список
        response = self.pf.get_pets_list()
        # должна быть ошибка 403 (доступ запрещен)
        assert response['status'] == 403

    # 20: API с неверным ключом авторизации
    def test_api20(self):
        # устанавливаем неверный ключ авторизации
        self.pf.auth_key = "invalid_key"
        response = self.pf.get_pets_list()
        assert response['status'] == 403