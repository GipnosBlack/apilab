import hashlib
import aiohttp

transcription_cache = {}

async def transcribe_voice(file_bytes: bytes, api_key: str) -> dict:
    file_hash = hashlib.md5(file_bytes).hexdigest()
    
    if file_hash in transcription_cache:
        return {"success": True, "text": transcription_cache[file_hash], "cached": True}
    
    try:
        async with aiohttp.ClientSession() as session:
            data = aiohttp.FormData()
            data.add_field('file', file_bytes, filename='voice.ogg', content_type='audio/ogg')
            
            async with session.post(
                'https://api.speech2text.ru/v2/stt',
                headers={'Authorization': f'Bearer {api_key}'},
                data=data
            ) as resp:
                result = await resp.json()
                
                if resp.status == 200 and result.get('result'):
                    text = result['result'][0]['alternatives'][0]['text']
                    transcription_cache[file_hash] = text
                    return {"success": True, "text": text, "cached": False}
                else:
                    return {"success": False, "error": result.get('error', 'Unknown API error')}
                    
    except Exception as e:
        return {"success": False, "error": str(e)}