from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import os
import uuid
from typing import List

app = FastAPI(
    title="Audio Processing API",
    description="API для обработки аудио файлов и преобразования в текст",
    version="1.0.0"
)

# Поддерживаемые аудио форматы
SUPPORTED_AUDIO_FORMATS = [
    'audio/mpeg',  # mp3
    'audio/wav',  # wav
    'audio/ogg',  # ogg
    'audio/x-wav',  # wav
    'audio/mp4',  # m4a
    'audio/x-m4a',  # m4a
]


@app.post("/zvonok")
async def process_audio(file: UploadFile = File(..., description="Загрузите аудио файл")):
    """
    Обрабатывает аудио файл и возвращает распознанный текст

    - **file**: Аудио файл в формате MP3, WAV, OGG, M4A
    """
    # Проверяем формат файла
    if file.content_type not in SUPPORTED_AUDIO_FORMATS:
        raise HTTPException(
            status_code=400,
            detail=f"Неподдерживаемый формат файла: {file.content_type}. " +
                   f"Поддерживаемые форматы: {', '.join(SUPPORTED_AUDIO_FORMATS)}"
        )

    try:
        # Читаем содержимое файла
        contents = await file.read()

        # Проверяем размер файла (максимум 10MB)
        max_size = 10 * 1024 * 1024  # 10MB
        if len(contents) > max_size:
            raise HTTPException(
                status_code=400,
                detail="Файл слишком большой. Максимальный размер: 10MB"
            )


        # # Сохраняем файл для демонстрации (в реальном приложении можно пропустить)
        # upload_dir = "uploads"
        # os.makedirs(upload_dir, exist_ok=True)
        #
        # file_extension = file.filename.split('.')[-1] if '.' in file.filename else 'audio'
        # unique_filename = f"{uuid.uuid4()}.{file_extension}"
        # file_path = os.path.join(upload_dir, unique_filename)
        #
        # with open(file_path, "wb") as f:
        #     f.write(contents)
        # === СОХРАНЕНИЕ ФАЙЛА В ДИРЕКТОРИЮ files ===
        files_dir = "files"
        os.makedirs(files_dir, exist_ok=True)  # Создаем директорию если её нет

        # Генерируем уникальное имя файла с оригинальным расширением
        if '.' in file.filename:
            file_extension = file.filename.split('.')[-1]
            original_name = '.'.join(file.filename.split('.')[:-1])  # имя без расширения
        else:
            file_extension = 'audio'
            original_name = file.filename

        # Создаем имя файла: оригинальное_имя_время.расширение
        import datetime
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_filename = f"{original_name}_{timestamp}.{file_extension}"

        # Полный путь для сохранения
        file_path = os.path.join(files_dir, safe_filename)

        # Сохраняем файл
        with open(file_path, "wb") as f:
            f.write(contents)

        print(f"Файл сохранен: {file_path}")  # Для отладки

        # === КОНЕЦ СОХРАНЕНИЯ ФАЙЛА ===

        # ЗДЕСЬ БУДЕТ ВАША ЛОГИКА ОБРАБОТКИ ЧЕРЕЗ ИИ
        # Например:
        # text_result = await your_ai_service.process_audio(file_path)
        # или
        # text_result = await your_ai_service.process_audio_bytes(contents)

        # Заглушка для демонстрации
        text_result = "Это пример текста, распознанного из аудио сообщения. " \
                      "Здесь будет текст из вашего звонка после обработки ИИ."

        return {
            "text": text_result,
            "filename": file.filename,
            "file_size": len(contents),
            "message": "Аудио успешно обработано"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка при обработке аудио: {str(e)}"
        )


@app.get("/")
async def root():
    return {"message": "Audio Processing API работает! Перейдите на /docs для тестирования"}


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "audio_processor"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)