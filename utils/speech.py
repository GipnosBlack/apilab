import hashlib
import aiohttp

transcription_cache = {}

async def transcribe_voice(file_bytes: bytes, api_key: str) -> dict:
    file_hash = hashlib.md5(file_bytes).hexdigest()
    
    if file_hash in transcription_cache:
        return {"success": True, "text": transcription_cache[file_hash], "cached": True}
    
    try:
        async with aiohttp.ClientSession() as session:
            # Актуальный эндпоинт v2
            url = 'https://api.speech2text.ru/v2/stt'
            
            # Формируем multipart/form-data правильно
            data = aiohttp.FormData()
            data.add_field(
                'file', 
                file_bytes, 
                filename='voice.ogg', 
                content_type='audio/ogg; codecs=opus'  # <-- Важно: указываем кодек
            )
            
            headers = {
                'Authorization': f'Bearer {api_key}',
                # Не указываем Content-Type вручную — aiohttp сам выставит boundary
            }
            
            async with session.post(url, headers=headers, data=data) as resp:
                # Логируем статус для отладки
                print(f"🔊 API Response: {resp.status}")
                
                if resp.status == 200:
                    result = await resp.json()
                    if result.get('result'):
                        text = result['result'][0]['alternatives'][0]['text']
                        transcription_cache[file_hash] = text
                        return {"success": True, "text": text, "cached": False}
                    else:
                        return {"success": False, "error": "Empty result from API"}
                elif resp.status == 404:
                    return {"success": False, "error": "API endpoint not found (404). Check URL and key."}
                elif resp.status == 401:
                    return {"success": False, "error": "Invalid API key (401)."}
                else:
                    error_text = await resp.text()
                    return {"success": False, "error": f"HTTP {resp.status}: {error_text[:200]}"}
                    
    except Exception as e:
        return {"success": False, "error": str(e)}