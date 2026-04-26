from rest_framework.decorators import api_view
from django.db.models import Q
from rest_framework.response import Response
from base.models import Room, Message
from rest_framework import status
from .serializers import RoomSerializer, MessageSerializer
from base.api import serializers


@api_view(['GET'])
def getRoutes(request):
    routes = [                  # only allows GET requests
        'GET /api',
        'GET /api/rooms',
        'GET /api/rooms/:id',
        'GET /api/messages',
        'GET /api/message/:id',
        'POST /api/messages/create/:room_id',
        'DELETE /api/messages/:message_id/delete',
        
    ]
    return Response(routes)             #return routes in JSON

@api_view(['GET'])
def getRooms(request):
    q = request.GET.get('q', '')
    topic = request.GET.get('topic', '')
    
    rooms = Room.objects.filter(
        Q(name__icontains=q) |
        Q(topic__name__icontains=q)
    )
    
    if topic:
        rooms = rooms.filter(topic__name__icontains=topic)
  
    # rooms = Room.objects.all()                  # fetch all rooms from DB
    # room_count = rooms.count()
    
    serializer = RoomSerializer(rooms, many=True)       # many=True 
    data = {
        "count": rooms.count(),
        "rooms": serializer.data
    }
    
    return Response(data)                    # return all rooms in JSON

@api_view(['GET'])
def getRoom(request, pk):                       # get room only specific user
    room = Room.objects.get(id=pk)
    serializer = RoomSerializer(room, many=False)                # many=False return one room JSON data 
    return Response(serializer.data)

@api_view(['GET'])
def getMessages(request):
    messages = Message.objects.all()
    serializer = MessageSerializer(messages, many=True)
    return Response(serializer.data)

@api_view(['GET'])
def getMessage(request, id):
    message = Message.objects.get(id=id)
    serializer = MessageSerializer(message, many=False)
    return Response(serializer.data)


@api_view(['POST'])
def createMessage(request, room_id):
    room = Room.objects.get(id=room_id)
    user = request.user
    
    if not request.user.is_authenticated:
        return Response("AUTH REQUIRED")
    
    data = {
        
        'user': user.id,
        'room': room.id,
        'body': request.data.get('body')
    }
    
    serializer = MessageSerializer(data=data)
    
    if serializer.is_valid():
        serializer.save()
        
    # serializer = MessageSerializer(message)
    return Response(serializer.data)


@api_view(['DELETE'])
def deleteMessage(request, message_id):
    # room = Room.objects.get(id=room_id)
    message = Message.objects.get(id=message_id)
    user = request.user
    
    if not request.user.is_authenticated:
        return Response('AUTH REQUIRED')
    
    message.delete()
    return Response("message deleted")
    
