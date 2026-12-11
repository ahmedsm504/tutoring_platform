"""ملف المعلمة والمشرفة: المستوى والخبرة والإجازة، وورق البطاقة والإجازة.

الورق (صور أو PDF) بيتحفظ جوه قاعدة البيانات في StaffDocument مش كملف
ليه لينك عام، والصور بتتصغر وتتحول JPEG قبل الحفظ (وده كمان بيشيل أي
بيانات مخفية زي مكان التصوير من الصورة)."""
from io import BytesIO

from PIL import Image, ImageOps, UnidentifiedImageError

from .models import STAFF_LEVEL_CHOICES, StaffDocument

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_SIDE = 2000
DOC_FIELDS = (('id_front', 'doc_id_front'), ('id_back', 'doc_id_back'), ('ijaza', 'doc_ijaza'))
LEVELS = {k for k, _ in STAFF_LEVEL_CHOICES}


class UploadError(ValueError):
    pass


def process_upload(f):
    """بيرجع (bytes, content_type) جاهزين للحفظ، أو UploadError برسالة واضحة."""
    if f.size > MAX_UPLOAD_BYTES:
        raise UploadError('الملف أكبر من 10 ميجا.')
    data = f.read()
    if data[:5] == b'%PDF-':
        return data, 'application/pdf'
    try:
        im = Image.open(BytesIO(data))
        im.verify()
        im = Image.open(BytesIO(data))
        im = ImageOps.exif_transpose(im)
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError):
        raise UploadError('الملف لازم يكون صورة (JPG أو PNG) أو PDF.')
    if im.mode not in ('RGB', 'L'):
        im = im.convert('RGB')
    im.thumbnail((MAX_SIDE, MAX_SIDE))
    out = BytesIO()
    im.save(out, 'JPEG', quality=85, optimize=True)
    return out.getvalue(), 'image/jpeg'


def save_profile_fields(obj, post):
    level = (post.get('level') or '').strip()
    obj.level = level if level in LEVELS else ''
    years = (post.get('experience_years') or '').strip()
    obj.experience_years = int(years) if years.isdigit() and int(years) < 80 else None
    obj.has_ijaza = post.get('has_ijaza') in ('1', 'on', 'yes')
    obj.ijaza_details = (post.get('ijaza_details') or '').strip()[:255] if obj.has_ijaza else ''


def owner_kwargs(obj):
    from .models import Teacher
    return {'teacher': obj} if isinstance(obj, Teacher) else {'supervisor': obj}


def save_documents(obj, files, user=None):
    """بيحفظ أي ورق اترفع (وبيبدّل القديم من نفس النوع). بيرجع رسايل الأخطاء لو فيه."""
    errors = []
    for kind, field in DOC_FIELDS:
        f = files.get(field)
        if not f:
            continue
        label = dict(StaffDocument.KIND_CHOICES)[kind]
        try:
            content, ctype = process_upload(f)
        except UploadError as e:
            errors.append(f'{label}: {e}')
            continue
        StaffDocument.objects.update_or_create(
            kind=kind, **owner_kwargs(obj),
            defaults={'content': content, 'content_type': ctype, 'size': len(content),
                      'uploaded_by': user if getattr(user, 'is_authenticated', False) else None},
        )
    return errors


def documents_by_kind(obj):
    docs = {d.kind: d for d in obj.documents.defer('content')}
    return [(kind, label, docs.get(kind)) for kind, label in StaffDocument.KIND_CHOICES]


def documents_by_kind_empty():
    return [(kind, label, None) for kind, label in StaffDocument.KIND_CHOICES]
