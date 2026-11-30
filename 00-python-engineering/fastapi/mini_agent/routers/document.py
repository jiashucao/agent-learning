from fastapi import APIRouter,UploadFile

router = APIRouter(prefix="/documents", tags=["Document"])

@router.post("")
async def upload_document(file: UploadFile):
    # 处理上传的文件
    content = await file.read()
    # 在这里可以将文件内容保存到数据库或进行其他处理
    return {
        "filename": file.filename,
        "content_type": file.content_type,
        "size": len(content)
    }