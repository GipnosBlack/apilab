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
    
    try:
        async with aiohttp.ClientSession() as session:
            # 1. Создаем задачу (POST /tasks/create/file)
            url_create = 'https://speech2text.ru/api/v2/tasks/create/file'
            
            data = aiohttp.FormData()
            # Поле 'file' обязательно
            data.add_field('file', file_bytes, filename='voice.ogg', content_type='audio/ogg')
            # Параметр языка (по умолчанию auto, но лучше указать ru для русских ГС)
            data.add_field('language', 'ru')
            # Idempotency-Key важен для безопасности повторов, но для теста можно сгенерировать случайный
            idem_key = str(uuid.uuid4())
            
            headers = {
                'Authorization': f'Bearer {api_key}',
                'Idempotency-Key': idem_key
            }
            
            print(f"🔊 Sending request to create task...")
            async with session.post(url_create, headers=headers, data=data) as resp:
                if resp.status != 200 and resp.status != 201:
                    error_text = await resp.text()
                    return {"success": False, "error": f"Create failed ({resp.status}): {error_text[:200]}"}
                
                result_json = await resp.json()
                task_uuid = result_json.get('uuid')
                
                if not task_uuid:
                    return {"success": False, "error": "No UUID in response"}
                
                print(f"🔊 Task created: {task_uuid}. Waiting for completion...")
                
                # 2. Опрос статуса задачи (GET /tasks/{uuid})
                # Ждем до 30 секунд (для коротких ГС обычно хватает 5-10 сек)
                max_wait = 30
                wait_interval = 2
                
                for _ in range(max_wait // wait_interval):
                    await asyncio.sleep(wait_interval)
                    
                    url_status = f'https://speech2text.ru/api/v2/tasks/{task_uuid}'
                    async with session.get(url_status, headers={'Authorization': f'Bearer {api_key}'}) as status_resp:
                        if status_resp.status == 200:
                            status_data = await status_resp.json()
                            current_status = status_data.get('status')
                            
                            if current_status == 'completed':
                                break
                            elif current_status == 'failed':
                                return {"success": False, "error": "Task failed on server side"}
                            # Если queued или processing — продолжаем ждать
                        else:
                            return {"success": False, "error": f"Status check failed: {status_resp.status}"}
                else:
                    return {"success": False, "error": "Timeout waiting for transcription"}
                
                # 3. Скачиваем результат в формате txt (GET /tasks/{uuid}/result/txt)
                url_result = f'https://speech2text.ru/api/v2/tasks/{task_uuid}/result/txt'
                async with session.get(url_result, headers={'Authorization': f'Bearer {api_key}'}) as res_resp:
                    if res_resp.status == 200:
                        text_content = await res_resp.text(encoding='utf-8')
                        
                        # Сохраняем в кэш
                        transcription_cache[file_hash] = text_content
                        
                        return {"success": True, "text": text_content.strip(), "cached": False}
                    else:
                        return {"success": False, "error": f"Download result failed: {res_resp.status}"}
                    
    except Exception as e:
        return {"success": False, "error": str(e)}