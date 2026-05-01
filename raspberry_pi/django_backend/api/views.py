import json

from django.http import JsonResponse, HttpResponseBadRequest
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt

from .models import Destilat, InventoryItem, InventorySession


def ping_device(request):
    return JsonResponse({
        "status": "online",
        "device": "Raspberry Pi",
        "message": "Ping úspěšný! Django a malina komunikují."
    })


def get_all_destilaty(request):
    # Vytáhneme všechny objekty a převedeme je na seznam slovníků
    data = []
    for dest in Destilat.objects.values('name', 'ean', 'max_volume', 'image'):
        image_name = dest.get('image')
        if image_name:
            dest['image'] = request.build_absolute_uri(settings.MEDIA_URL + image_name)
        data.append(dest)
    return JsonResponse(data, safe=False)


def _get_current_inventory_session() -> InventorySession:
    session = InventorySession.objects.order_by('-created_at').first()
    if session is None:
        session = InventorySession.objects.create(description='Automaticky vytvořená inventura')
    return session


def get_current_inventory_items(request):
    session = _get_current_inventory_session()
    items = InventoryItem.objects.filter(session=session).select_related('destilat')
    data = []
    for item in items:
        image_url = ''
        if item.destilat.image:
            image_url = request.build_absolute_uri(settings.MEDIA_URL + item.destilat.image)
        data.append({
            'id': item.pk,
            'session_id': session.pk,
            'destilat_name': item.destilat.name,
            'name': item.destilat.name,
            'ean': item.destilat.ean,
            'max_volume': float(item.destilat.max_volume),
            'volume': item.volume,
            'image': image_url,
        })
    return JsonResponse({'session': session.pk, 'items': data}, safe=False)


@csrf_exempt
def update_inventory_item(request, item_id):
    if request.method != 'POST':
        return HttpResponseBadRequest('Použij POST pro aktualizaci položky.')

    try:
        payload = json.loads(request.body.decode('utf-8'))
    except json.JSONDecodeError:
        return HttpResponseBadRequest('Neplatný JSON.')

    volume = payload.get('volume')
    if volume is None:
        return HttpResponseBadRequest('volume je povinné.')

    try:
        item = InventoryItem.objects.get(pk=item_id)
    except InventoryItem.DoesNotExist:
        return HttpResponseBadRequest('Inventurní položka neexistuje.')

    item.volume = volume
    item.save()

    destilat = item.destilat
    return JsonResponse({
        'id': item.pk,
        'session_id': item.session.pk,
        'destilat_name': destilat.name,
        'ean': destilat.ean,
        'max_volume': float(destilat.max_volume),
        'volume': item.volume,
    })


@csrf_exempt
def add_inventory_item(request):
    if request.method != 'POST':
        return HttpResponseBadRequest('Použij POST pro přidání položky.')

    try:
        payload = json.loads(request.body.decode('utf-8'))
    except json.JSONDecodeError:
        return HttpResponseBadRequest('Neplatný JSON.')

    name = payload.get('name')
    ean = payload.get('ean')
    volume = payload.get('volume')

    if volume is None:
        return HttpResponseBadRequest('volume je povinné.')

    try:
        if name:
            destilat = Destilat.objects.get(name=name)
        elif ean:
            destilat = Destilat.objects.get(ean=ean)
        else:
            return HttpResponseBadRequest('name nebo ean je povinné.')
    except Destilat.DoesNotExist:
        return HttpResponseBadRequest('Destilát nebyl nalezen.')

    session = _get_current_inventory_session()
    item = InventoryItem.objects.create(session=session, destilat=destilat, volume=volume)

    return JsonResponse({
        'id': item.pk,
        'session_id': session.pk,
        'destilat_name': item.destilat.name,
        'ean': item.destilat.ean,
        'volume': item.volume,
    })
