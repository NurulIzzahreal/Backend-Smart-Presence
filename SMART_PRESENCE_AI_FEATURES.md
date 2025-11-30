# Smart Presence (Absensi Cerdas) Backend with AI Features

## Overview
This document describes the AI-powered features implemented for the Smart Presence backend system. The system now includes facial recognition capabilities for student identification and verification.

## AI Features Implemented

### 1. Facial Recognition System
- **Face Registration**: Students can register their faces for identification
- **Face Verification**: Verify student identity during attendance
- **Face Recognition**: Identify students by their faces without knowing their ID
- **Face Encoding Storage**: Store face encodings securely in the database

### 2. AI-Enhanced Attendance
- **Optional Face Verification**: Add face verification to regular attendance creation
- **Mandatory AI Verification**: Dedicated endpoint requiring face verification for attendance
- **Integration with Existing Systems**: Works with class sessions and geolocation validation

### 3. AI Model Management
- **Model Storage**: Save and load face encodings
- **Statistics**: Track AI model usage and storage
- **Management Utilities**: Register, unregister, and manage face data

## API Endpoints

### Authentication & Authorization (Existing)
- `POST /auth/login` - Traditional login with username/password
- `POST /auth/login-custom` - Custom login endpoint
- `GET /auth/me` - Get current user information

### Face Recognition Endpoints
- `POST /face/register/{user_id}` - Register face for a user
- `POST /face/verify/{user_id}` - Verify user's identity with face
- `POST /face/recognize` - Recognize user by face
- `DELETE /face/unregister/{user_id}` - Remove face registration
- `GET /face/stats` - Get AI model statistics

### Attendance with AI Verification
- `POST /attendance/` - Create attendance (optional face verification)
- `POST /attendance/ai-verify` - Create attendance with mandatory face verification

### Class Sessions (Enhanced)
- `POST /class-sessions/` - Create class session with geolocation constraints
- `GET /class-sessions/` - List class sessions
- `GET /class-sessions/{id}` - Get specific class session
- `PUT /class-sessions/{id}` - Update class session
- `DELETE /class-sessions/{id}` - Delete class session

### Attendance Statistics
- `GET /attendance-stats/summary` - Overall attendance summary
- `GET /attendance-stats/daily` - Daily attendance statistics
- `GET /attendance-stats/users` - User-level attendance statistics
- `GET /attendance-stats/classes` - Class-level attendance statistics
- `GET /attendance-stats/report` - Comprehensive attendance report

## Technical Implementation

### Libraries Used
- **face-recognition**: For facial recognition and encoding
- **OpenCV**: For image processing
- **NumPy**: For numerical computations
- **Pillow**: For image manipulation

### Database Schema Changes
Added `face_encoding` column to the `users` table to store face encodings as binary data.

### Security Features
- Face encodings stored securely as binary data
- Face verification required for sensitive operations
- Integration with existing JWT-based authentication
- Geolocation validation for class-based attendance

## Installation Requirements
Added the following AI libraries to requirements.txt:
```
opencv-python>=4.10.0
face-recognition>=1.3.0
numpy>=1.24.3
pillow>=10.0.1
```

## Usage Examples

### 1. Register a Student's Face
```bash
curl -X POST "http://localhost:8000/face/register/1" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: multipart/form-data" \
  -F "image=@path/to/student_photo.jpg"
```

### 2. Create Attendance with Face Verification
```bash
curl -X POST "http://localhost:8000/attendance/ai-verify?user_id=1&class_session_id=1" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: multipart/form-data" \
  -F "face_image=@path/to/current_photo.jpg"
```

### 3. Recognize a Student by Face
```bash
curl -X POST "http://localhost:8000/face/recognize" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: multipart/form-data" \
  -F "image=@path/to/unknown_person.jpg"
```

## Benefits
1. **Enhanced Security**: Prevents attendance fraud through biometric verification
2. **Convenience**: Students can be identified without remembering IDs
3. **Accuracy**: AI-powered facial recognition reduces human error
4. **Scalability**: System can handle large numbers of students
5. **Integration**: Seamlessly integrates with existing attendance workflows

## Future Enhancements
1. **Liveness Detection**: Prevent photos or videos from being used for verification
2. **Multiple Face Templates**: Store multiple images per student for better accuracy
3. **Real-time Processing**: Optimize for faster face recognition
4. **Privacy Controls**: Enhanced privacy features for student data
5. **Mobile Integration**: Direct integration with Flutter frontend for camera capture