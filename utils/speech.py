import hashlib
import aiohttp
import asyncio
import uuid

transcription_cache = {}

async def transcribe_voice(file_bytes: bytes, api_key: str) -> dict:
    file_hash = hashlib.md5(file_bytes).hexdigest()
    
    # Проверка кэша
    if file_hash in transcription_cache:
        return {"success": True, "text": transcription_cache[file_hash], "cached": True}
    
    # Отладка: проверяем, есть ли ключ вообще
    if not api_key or len(api_key) < 10:
        return {"success": False, "error": "API Key is missing or too short"}
        
    print(f"🔊 Using API Key ending with: ...{api_key[-4:]}") # Логируем последние 4 символа
    
    try:
        async with aiohttp.ClientSession() as session:
            url_create = 'https://speech2text.ru/api/v2/tasks/create/file'
            
            data = aiohttp.FormData()
            data.add_field('file', file_bytes, filename='voice.ogg', content_type='audio/ogg')
            data.add_field('language', 'ru')
            
            idem_key = str(uuid.uuid4())
            
            # ВАЖНО: Формируем заголовок строго как в доке: "Bearer <ключ>"
            headers = {
                'Authorization': f'Bearer {api_key.strip()}', # strip() убирает случайные пробелы
                'Idempotency-Key': idem_key
            }
            
            print(f"🔊 Sending POST to {url_create}")
            async with session.post(url_create, headers=headers, data=data) as resp:
                status_code = resp.status
                
                if status_code == 200 or status_code == 201:
                    result_json = await resp.json()
                    task_uuid = result_json.get('uuid')
                    
                    if not task_uuid:
                        return {"success": False, "error": "No UUID in response"}
                    
                    print(f"🔊 Task created: {task_uuid}. Polling...")
                    
                    # Ожидание завершения
                    max_wait = 30
                    wait_interval = 2
                    
                    for _ in range(max_wait // wait_interval):
                        await asyncio.sleep(wait_interval)
                        
                        url_status = f'https://speech2text.ru/api/v2/tasks/{task_uuid}'
                        # Для GET тоже используем тот же заголовок
                        async with session.get(url_status, headers={'Authorization': f'Bearer {api_key.strip()}'}) as status_resp:
                            if status_resp.status == 200:
                                status_data = await status_resp.json()
                                current_status = status_data.get('status')
                                
                                if current_status == 'completed':
                                    break
                                elif current_status == 'failed':
                                    return {"success": False, "error": "Task failed on server"}
                            else:
                                err_txt = await status_resp.text()
                                return {"success": False, "error": f"Status check failed ({status_resp.status}): {err_txt[:100]}"}
                    else:
                        return {"success": False, "error": "Timeout waiting for completion"}
                    
                    # Скачивание результата
                    url_result = f'https://speech2text.ru/api/v2/tasks/{task_uuid}/result/txt'
                    async with session.get(url_result, headers={'Authorization': f'Bearer {api_key.strip()}'}) as res_resp:
                        if res_resp.status == 200:
                            text_content = await res_resp.text(encoding='utf-8')
                            transcription_cache[file_hash] = text_content
                            return {"success": True, "text": text_content.strip(), "cached": False}
                        else:
                            err_txt = await res_resp.text()
                            return {"success": False, "error": f"Download failed ({res_resp.status}): {err_txt[:100]}"}
                            
                elif status_code == 401:
                    error_body = await resp.text()
                    print(f"❌ Auth Error Body: {error_body}")
                    return {"success": False, "error": f"Auth Failed (401). Check key validity. Details: {error_body[:150]}"}
                else:
                    error_body = await resp.text()
                    return {"success": False, "error": f"HTTP {status_code}: {error_body[:200]}"}
                    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"success": False, "error": f"Exception: {str(e)}"}