import json
from channels.generic.websocket import AsyncWebsocketConsumer
from .models import ProctoringLog
from exams.models import ExamSession

class ProctoringConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.session_id = self.scope['url_route']['kwargs']['session_id']
        self.room_group_name = f'proctoring_{self.session_id}'

        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )

        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        data = json.loads(text_data)
        violation_type = data['violation_type']
        description = data['description']

        # Save to database
        session = ExamSession.objects.get(id=self.session_id)
        ProctoringLog.objects.create(
            session=session,
            violation_type=violation_type,
            description=description
        )

        # Send to group
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                'type': 'violation_alert',
                'violation_type': violation_type,
                'description': description,
            }
        )

    async def violation_alert(self, event):
        await self.send(text_data=json.dumps({
            'violation_type': event['violation_type'],
            'description': event['description'],
        }))