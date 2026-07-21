from fastapi import Request

from mongoforge.services.documents import DocumentService


def document_service(request: Request) -> DocumentService:
    return request.app.state.document_service
