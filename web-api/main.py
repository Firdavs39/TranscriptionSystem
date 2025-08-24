# main.py - Полная версия с улучшенной постобработкой
import os
import tempfile
import logging
import re
from pathlib import Path
from datetime import datetime

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from faster_whisper import WhisperModel
import uvicorn

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ===== ФУНКЦИИ ПОСТОБРАБОТКИ =====

def fix_transliteration(text):
    """Исправляет латинскую транслитерацию на кириллицу"""
    
    transliteration_fixes = {
        # Частые слова
        r'\bprivet\b': 'привет',
        r'\bspasibo\b': 'спасибо',
        r'\bpozhaluysta\b': 'пожалуйста',
        r'\bzdravstvuyte\b': 'здравствуйте',
        r'\bhorosho\b': 'хорошо',
        r'\bda\b': 'да',
        r'\bnet\b': 'нет',
        r'\bchto\b': 'что',
        r'\bkak\b': 'как',
        r'\beto\b': 'это',
        r'\bsegodnya\b': 'сегодня',
        r'\bzavtra\b': 'завтра',
        r'\bvchera\b': 'вчера',
        r'\bseychas\b': 'сейчас',
        r'\bpotom\b': 'потом',
        r'\bmozhno\b': 'можно',
        r'\bnuzhno\b': 'нужно',
        r'\bnado\b': 'надо',
        r'\bocheny\b': 'очень',
        r'\brabota\b': 'работа',
        r'\bvremya\b': 'время',
    }
    
    for latin, cyrillic in transliteration_fixes.items():
        text = re.sub(latin, cyrillic, text, flags=re.IGNORECASE)
    
    return text

def capitalize_proper_names(text):
    """Капитализация имен и фамилий"""
    
    # Узбекские имена (основные)
    uzbek_names = [
        'абдулла', 'абдурахман', 'абдулазиз', 'азиз', 'азизбек', 'акмал', 'алишер',
        'анвар', 'арслан', 'аскар', 'асқар', 'ахмад', 'ахмед', 'баходир', 'баҳодир',
        'бахтиёр', 'бобур', 'ботир', 'даврон', 'дилшод', 'жамшид', 'жасур', 'зафар',
        'иброхим', 'икром', 'илхом', 'ислом', 'исмоил', 'камол', 'карим', 'комил',
        'мадина', 'малик', 'мансур', 'махмуд', 'мирзо', 'муҳаммад', 'мухаммад',
        'мурод', 'нодир', 'нозим', 'олим', 'отабек', 'равшан', 'рустам', 'саид',
        'салим', 'санжар', 'сардор', 'султон', 'темур', 'тимур', 'улугбек', 'улуғбек',
        'умар', 'умид', 'фаррух', 'фархад', 'фарход', 'фирдавс', 'хабиб', 'хаким',
        'хамид', 'хасан', 'хуршид', 'шавкат', 'шариф', 'шахзод', 'шерзод', 'элдор',
        'юсуф', 'якуб', 'ясин',
        # Женские имена
        'азиза', 'айгул', 'алия', 'амина', 'анора', 'асал', 'барно', 'бахора',
        'гулнора', 'гулноза', 'дилбар', 'дилноза', 'диля', 'динора', 'зарина',
        'зилола', 'зухра', 'камола', 'карима', 'лайло', 'лола', 'мадина', 'малика',
        'маржона', 'мархабо', 'махбуба', 'мехри', 'мохира', 'мунира', 'муниса',
        'надира', 'нафиса', 'нигора', 'нилуфар', 'нодира', 'нозима', 'озода',
        'ойша', 'раъно', 'робия', 'сабина', 'саида', 'салима', 'самира', 'саодат',
        'севара', 'ситора', 'сохиба', 'умида', 'фарида', 'фатима', 'феруза',
        'фотима', 'хадича', 'халима', 'хамида', 'хилола', 'холида', 'хуршида',
        'шахло', 'шахноза', 'шахризода', 'шодия', 'шоира', 'юлдуз'
    ]
    
    # Русские имена (основные)
    russian_names = [
        'александр', 'александра', 'алексей', 'алена', 'алёна', 'анастасия',
        'андрей', 'анна', 'антон', 'артем', 'артём', 'артур', 'борис', 'вадим',
        'валентина', 'валерий', 'василий', 'вера', 'виктор', 'виктория', 'виталий',
        'владимир', 'владислав', 'галина', 'геннадий', 'георгий', 'григорий',
        'даниил', 'дарья', 'денис', 'дмитрий', 'евгений', 'евгения', 'егор',
        'екатерина', 'елена', 'елизавета', 'иван', 'игорь', 'илья', 'инна',
        'ирина', 'карина', 'кирилл', 'константин', 'кристина', 'ксения', 'лариса',
        'лев', 'леонид', 'лидия', 'любовь', 'людмила', 'максим', 'маргарита',
        'марина', 'мария', 'марк', 'матвей', 'михаил', 'надежда', 'наталья',
        'никита', 'николай', 'нина', 'оксана', 'олег', 'ольга', 'павел', 'петр',
        'пётр', 'полина', 'роман', 'руслан', 'светлана', 'сергей', 'софия',
        'станислав', 'степан', 'тамара', 'татьяна', 'тимофей', 'тимур', 'федор',
        'фёдор', 'юлия', 'юрий', 'яна', 'ярослав'
    ]
    
    # Фамилии
    surnames = [
        # Узбекские
        'абдуллаев', 'абдуллаева', 'азизов', 'азизова', 'алимов', 'алимова',
        'ахмедов', 'ахмедова', 'валиев', 'валиева', 'ганиев', 'ганиева',
        'джураев', 'джураева', 'закиров', 'закирова', 'ибрагимов', 'ибрагимова',
        'исмаилов', 'исмаилова', 'каримов', 'каримова', 'махмудов', 'махмудова',
        'мирзаев', 'мирзаева', 'назаров', 'назарова', 'рахимов', 'рахимова',
        'рахманов', 'рахманова', 'рашидов', 'рашидова', 'саидов', 'саидова',
        'салимов', 'салимова', 'султанов', 'султанова', 'турсунов', 'турсунова',
        'умаров', 'умарова', 'усманов', 'усманова', 'хасанов', 'хасанова',
        'ходжаев', 'ходжаева', 'шарипов', 'шарипова', 'юлдашев', 'юлдашева',
        'юсупов', 'юсупова', 'якубов', 'якубова',
        # Русские
        'иванов', 'иванова', 'петров', 'петрова', 'сидоров', 'сидорова',
        'смирнов', 'смирнова', 'кузнецов', 'кузнецова', 'попов', 'попова',
        'васильев', 'васильева', 'соколов', 'соколова', 'михайлов', 'михайлова',
        'новиков', 'новикова', 'федоров', 'федорова', 'морозов', 'морозова',
        'волков', 'волкова', 'алексеев', 'алексеева', 'лебедев', 'лебедева',
        'семенов', 'семенова', 'егоров', 'егорова', 'павлов', 'павлова'
    ]
    
    # Объединяем все имена
    all_names = uzbek_names + russian_names + surnames
    
    for name in all_names:
        pattern = r'\b' + re.escape(name) + r'\b'
        text = re.sub(pattern, name.capitalize(), text, flags=re.IGNORECASE)
    
    # Имена с дефисом
    text = re.sub(r'\b([а-яёўқҳғa-z]+)-([а-яёўқҳғa-z]+)\b', 
                  lambda m: m.group(1).capitalize() + '-' + m.group(2).capitalize(), 
                  text, flags=re.IGNORECASE)
    
    return text

def capitalize_sentences(text):
    """Капитализация начала предложений"""
    if not text:
        return text
    
    # После точки, восклицательного и вопросительного знаков
    text = re.sub(r'([.!?]\s+)([а-яёўқҳғa-z])', 
                  lambda m: m.group(1) + m.group(2).upper(), text)
    
    # Первая буква текста
    if text and text[0].isalpha():
        text = text[0].upper() + text[1:]
    
    # Местоимение "я"
    text = re.sub(r'\bя\b', 'Я', text)
    
    # I для английского
    text = re.sub(r'\bi\b', 'I', text)
    
    return text

def capitalize_places(text):
    """Капитализация географических названий"""
    places = [
        'ташкент', 'тошкент', 'самарканд', 'самарқанд', 'бухара', 'бухоро',
        'хива', 'хорезм', 'наманган', 'андижан', 'андижон', 'фергана', 'фарғона',
        'нукус', 'карши', 'қарши', 'термез', 'ургенч', 'урганч', 'джизак', 'жиззах',
        'навои', 'навоий', 'гулистан', 'гулистон', 'каракалпакстан', 'қорақалпоғистон',
        'узбекистан', 'ўзбекистон', 'россия', 'москва', 'санкт-петербург',
        'казахстан', 'кыргызстан', 'таджикистан', 'туркменистан',
        'америка', 'англия', 'германия', 'франция', 'китай', 'япония', 'турция'
    ]
    
    for place in places:
        pattern = r'\b' + re.escape(place) + r'\b'
        text = re.sub(pattern, place.capitalize(), text, flags=re.IGNORECASE)
    
    return text

def fix_punctuation(text):
    """Исправление пробелов вокруг знаков препинания"""
    text = re.sub(r'\s+([,.!?;:])', r'\1', text)  # Убираем пробелы перед
    text = re.sub(r'([,.!?;:])\s*', r'\1 ', text)  # Один пробел после
    text = re.sub(r'\s+', ' ', text)  # Убираем двойные пробелы
    text = re.sub(r'"\s*([^"]*?)\s*"', r'"\1"', text)  # Кавычки
    return text.strip()

def postprocess_transcription(text):
    """Полная постобработка текста"""
    if not text:
        return text
    
    # 1. Исправление транслитерации
    text = fix_transliteration(text)
    
    # 2. Капитализация предложений
    text = capitalize_sentences(text)
    
    # 3. Капитализация имен
    text = capitalize_proper_names(text)
    
    # 4. Капитализация географических названий
    text = capitalize_places(text)
    
    # 5. Исправление пунктуации
    text = fix_punctuation(text)
    
    return text

# ===== ОСНОВНОЙ КОД API =====

app = FastAPI(
    title="HokimiyatAI Transcription API",
    description="API для транскрипции аудио на узбекском языке",
    version="4.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Загрузка модели
MODEL_PATH = r"C:\AI_Models\navaistt_v1_medium_ct2"

try:
    logger.info(f"Загрузка модели из {MODEL_PATH}...")
    model = WhisperModel(
        MODEL_PATH,
        device="cpu",
        compute_type="int8"
    )
    logger.info("✅ Модель загружена успешно!")
    MODEL_LOADED = True
except Exception as e:
    logger.error(f"❌ Ошибка загрузки модели: {e}")
    model = None
    MODEL_LOADED = False

@app.get("/")
async def root():
    return {
        "message": "HokimiyatAI Transcription API",
        "model": "navaistt_v1_medium_ct2",
        "status": "loaded" if MODEL_LOADED else "error",
        "features": ["capitalization", "punctuation", "transliteration_fix"],
        "version": "4.0.0"
    }

@app.get("/health")
async def health():
    return {
        "status": "healthy" if MODEL_LOADED else "unhealthy",
        "model_loaded": MODEL_LOADED
    }

@app.post("/api/transcribe")
async def transcribe(
    file: UploadFile = File(...),
    language: str = None
):
    """Транскрипция с постобработкой"""
    
    if not MODEL_LOADED:
        raise HTTPException(status_code=503, detail="Модель не загружена")
    
    try:
        # Сохранение файла
        suffix = Path(file.filename).suffix or ".wav"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_path = tmp_file.name
        
        logger.info(f"Транскрипция файла: {file.filename}")
        
        # Промпт для узбекского
        uzbek_prompt = """Ассалому алейкум яхшимисиз рахмат хайр мархамат
        бугун эртага кеча яна лекин ва ёки агар чунки
        мен сен биз улар бу шу уша қандай нима қачон"""
        
        # Транскрипция
        segments, info = model.transcribe(
            tmp_path,
            language=language or "uz",
            task="transcribe",
            beam_size=5,
            best_of=5,
            patience=1.0,
            temperature=0.0,
            initial_prompt=uzbek_prompt if not language or language == "uz" else None,
            vad_filter=True
        )
        
        # Сбор результатов
        full_text = ""
        segments_list = []
        
        for segment in segments:
            segment_text = segment.text.strip()
            # Постобработка каждого сегмента
            segment_text = postprocess_transcription(segment_text)
            
            full_text += segment_text + " "
            segments_list.append({
                "id": segment.id if hasattr(segment, 'id') else 0,
                "start": round(segment.start, 2),
                "end": round(segment.end, 2),
                "text": segment_text
            })
        
        # Постобработка полного текста
        full_text = postprocess_transcription(full_text.strip())
        
        # Удаление временного файла
        os.unlink(tmp_path)
        
        # Информация о языке
        detected_language = info.language if info else (language or "uz")
        language_probability = info.language_probability if info else 0.0
        
        logger.info(f"Транскрипция завершена. Язык: {detected_language}")
        
        return JSONResponse({
            "success": True,
            "result": {
                "text": full_text,
                "language": detected_language,
                "language_probability": float(language_probability),
                "segments": segments_list
            },
            "audio_info": {
                "filename": file.filename,
                "size": len(content),
                "model": "navaistt_v1_medium_ct2",
                "postprocessing": "enabled"
            }
        })
        
    except Exception as e:
        logger.error(f"Ошибка транскрипции: {e}")
        if 'tmp_path' in locals():
            try:
                os.unlink(tmp_path)
            except:
                pass
        
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": str(e)
            }
        )

@app.post("/api/transcribe/async") 
async def transcribe_async(file: UploadFile = File(...), language: str = None):
    """Асинхронная транскрипция"""
    return await transcribe(file, language)

@app.get("/api/task/{task_id}")
async def get_task_status(task_id: str):
    """Заглушка для совместимости"""
    return JSONResponse({
        "id": task_id,
        "status": "completed",
        "progress": 100,
        "result": {"text": "Completed", "segments": []}
    })

@app.get("/api/languages")
async def get_languages():
    return {
        "languages": [
            {"code": "uz", "name": "Узбекский", "native": "O'zbek"},
            {"code": "ru", "name": "Русский", "native": "Русский"},
            {"code": "en", "name": "Английский", "native": "English"},
            {"code": None, "name": "Автоопределение", "native": "Auto"}
        ],
        "recommended": "uz"
    }

if __name__ == "__main__":
    print("\n" + "="*60)
    print(" HokimiyatAI Transcription API v4.0")
    print("="*60)
    print(f" Модель: {MODEL_PATH}")
    print(f" Статус: {'✅ Загружена' if MODEL_LOADED else '❌ Ошибка'}")
    print(f" Функции: Капитализация, пунктуация, исправление транслитерации")
    print(f" Адрес: http://localhost:8000")
    print("="*60 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")