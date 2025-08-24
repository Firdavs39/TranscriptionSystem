import whisper
import torch

print('Проверка CUDA:', torch.cuda.is_available())
print('Загрузка модели Whisper large-v3...')
print('Это займет время при первом запуске (около 1.5 GB)')

# Модель автоматически скачается в C:\Users\ВашеИмя\.cache\whisper
model = whisper.load_model('large-v3')

print('Модель успешно загружена!')
print('Путь к модели:', whisper._MODELS['large-v3'])

# Тест транскрипции
test_audio = 'test.mp3'  # Положите любой mp3 файл для теста
# result = model.transcribe(test_audio)
# print('Тест транскрипции:', result['text'])
