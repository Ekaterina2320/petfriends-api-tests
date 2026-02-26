import requests #библиотека для отправки HTTP-запросов
import json
from typing import Dict, Any


# класс для взаимодействия с апи
class PetFriends:
    
    def __init__(self):
        self.base_url = "https://petfriends.skillfactory.ru/"
        self.auth_key = None

    # получение ключа
    def get_api_key(self, email: str, password: str) -> Dict[str, Any]:
        headers = {'email': email, 'password': password}
        response = requests.get(f"{self.base_url}api/key", headers=headers)
        
        # пытаемся распарсить ответ как JSON
        try:
            result = response.json()
        except json.JSONDecodeError:
            # если ответ не в формате JSON, сохраняем текст ответа
            result = response.text
            
        status = response.status_code
        # если запрос успешен и в ответе есть ключ, сохраняем его
        if status == 200 and 'key' in result:
            self.auth_key = result['key']
            
        return {'status': status, 'result': result}

    # получение списка питомцев
    def get_pets_list(self, filter: str = "") -> Dict[str, Any]:
        # проверяем наличие ключа авторизации
        if not self.auth_key:
            return {'status': 403, 'result': 'Auth key required'}
            
        headers = {'auth_key': self.auth_key}
        params = {'filter': filter}
        response = requests.get(f"{self.base_url}api/pets", headers=headers, params=params)
        
        try:
            result = response.json()
        except json.JSONDecodeError:
            result = response.text
            
        return {'status': response.status_code, 'result': result}

    # добавление нового питомца с фото
    def add_new_pet(self, name: str, animal_type: str, age: str, pet_photo: str) -> Dict[str, Any]:
        if not self.auth_key:
            return {'status': 403, 'result': 'Auth key required'}
            
        headers = {'auth_key': self.auth_key}
        
        try:
            # открываем файл с фото
            with open(pet_photo, 'rb') as file:
                # формируем данные для запроса
                files = {'pet_photo': file}
                data = {'name': name, 'animal_type': animal_type, 'age': age}
                
                response = requests.post(f"{self.base_url}api/pets", 
                                       headers=headers, 
                                       data=data, 
                                       files=files)
        except FileNotFoundError:
            # ошибка отсутствия файла
            return {'status': 400, 'result': f'File not found: {pet_photo}'}
        
        try:
            result = response.json()
        except json.JSONDecodeError:
            result = response.text
            
        return {'status': response.status_code, 'result': result}

    # удаление питомца по id
    def delete_pet(self, pet_id: str) -> Dict[str, Any]:
        if not self.auth_key:
            return {'status': 403, 'result': 'Auth key required'}
            
        headers = {'auth_key': self.auth_key}
        response = requests.delete(f"{self.base_url}api/pets/{pet_id}", headers=headers)
        
        try:
            result = response.json()
        except json.JSONDecodeError:
            result = response.text
            
        return {'status': response.status_code, 'result': result}

    # обновление информации о питомце
    def update_pet_info(self, pet_id: str, name: str = None, animal_type: str = None, age: str = None) -> Dict[str, Any]:
        if not self.auth_key:
            return {'status': 403, 'result': 'Auth key required'}
            
        headers = {'auth_key': self.auth_key}
        # собираем только те данные, которые были переданы
        data = {}
        if name is not None: 
            data['name'] = name
        if animal_type is not None: 
            data['animal_type'] = animal_type
        if age is not None: 
            data['age'] = age
            
        # проверяем, что есть данные для обновления
        if not data:
            return {'status': 400, 'result': 'No data to update'}
            
        response = requests.put(f"{self.base_url}api/pets/{pet_id}", headers=headers, data=data)
        
        try:
            result = response.json()
        except json.JSONDecodeError:
            result = response.text
            
        return {'status': response.status_code, 'result': result}

    # добавление питомца без фото
    def add_new_pet_simple(self, name: str, animal_type: str, age: str) -> Dict[str, Any]:
        if not self.auth_key:
            return {'status': 403, 'result': 'Auth key required'}
            
        headers = {'auth_key': self.auth_key}
        data = {'name': name, 'animal_type': animal_type, 'age': age}

        response = requests.post(f"{self.base_url}api/create_pet_simple", 
                               headers=headers, 
                               data=data)
        
        try:
            result = response.json()
        except json.JSONDecodeError:
            result = response.text
            
        return {'status': response.status_code, 'result': result}

    # добавление фотографии к существующему питомцу
    def add_pet_photo(self, pet_id: str, pet_photo: str) -> Dict[str, Any]:
        if not self.auth_key:
            return {'status': 403, 'result': 'Auth key required'}
            
        headers = {'auth_key': self.auth_key}
        
        try:
            # открываем файл с фото
            with open(pet_photo, 'rb') as file:
                files = {'pet_photo': file}

                response = requests.post(f"{self.base_url}api/pets/set_photo/{pet_id}", 
                                       headers=headers, 
                                       files=files)
        except FileNotFoundError:
            return {'status': 400, 'result': f'File not found: {pet_photo}'}
        
        try:
            result = response.json()
        except json.JSONDecodeError:
            result = response.text
            
        return {'status': response.status_code, 'result': result}