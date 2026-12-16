import hashlib
import aiohttp

transcription_cache = {}

async def transcribe_voice(file_bytes: bytes, api_key: str) -> dict:
    file_hash = hashlib.md5(file_bytes).hexdigest()
    
    if file_hash in transcription_cache:
        return {"success": True, "text": transcription_cache[file_hash], "cached": True}
    
    try:
        async with aiohttp.ClientSession() as session:
            # ВАЖНО: Попробуем X-API-Key, так как Bearer часто дает 404/401
            headers = {
                'X-API-Key': api_key, 
                # Если не сработает, раскомментируй следующую строку и закомментируй предыдущую:
                # 'Authorization': f'Bearer {api_key}'
            }
            
            data = aiohttp.FormData()
            # Указываем generic audio/ogg, чтобы сервер сам определил кодек
            data.add_field('file', file_bytes, filename='voice.ogg', content_type='audio/ogg')
            
            url = 'https://api.speech2text.ru/v2/stt'
            
            async with session.post(url, headers=headers, data=data) as resp:
                print(f"🔊 Status: {resp.status}")
                
                if resp.status == 200:
                    result = await resp.json()
                    # Структура ответа может отличаться. Пробуем найти текст везде.
                    text = ""
                    if isinstance(result, dict):
                        if 'result' in result and result['result']:
                            # Стандартная структура Yandex/Sber
                            alternatives = result['result'][0].get('alternatives', [])
                            if alternatives:
                                text = alternatives[0]['text']
                        elif 'text' in result:
                            text = result['text']
                        elif 'transcript' in result:
                            text = result['transcript']
                    
                    if text:
                        transcription_cache[file_hash] = text
                        return {"success": True, "text": text, "cached": False}
                    else:
                        return {"success": False, "error": f"No text in response: {str(result)[:100]}"}
                        
                else:
                    error_body = await resp.text()
                    return {"success": False, "error": f"HTTP {resp.status}: {error_body[:200]}"}
                    
    except Exception as e:
        return {"success": False, "error": str(e)}