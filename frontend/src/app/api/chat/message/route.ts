/**
 * Chat message proxy endpoint
 * Forwards messages from frontend to chatbot service with authentication
 */
import { NextRequest, NextResponse } from 'next/server';

const CHATBOT_SERVICE_URL = process.env.CHATBOT_SERVICE_URL || 'https://ys5555-cb-aibook.hf.space';

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();

    // Extract authentication from headers
    // In production, this would use Better Auth's auth.api.getSession()
    const authHeader = request.headers.get('authorization');
    const userId = request.headers.get('x-user-id');

    if (!authHeader || !userId) {
      return NextResponse.json(
        { error: 'Unauthorized' },
        { status: 401 }
      );
    }

    // Extract JWT token from Bearer auth
    const token = authHeader.replace('Bearer ', '');

    // Forward to chatbot service
    const response = await fetch(`${CHATBOT_SERVICE_URL}/chat/message`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-User-ID': userId,
        'X-JWT-Token': token,
      },
      body: JSON.stringify(body),
    });

    if (!response.ok) {
      const error = await response.json();
      return NextResponse.json(
        { error: error.detail || 'Chatbot service error' },
        { status: response.status }
      );
    }

    const data = await response.json();
    return NextResponse.json(data);
  } catch (error) {
    console.error('Chat message proxy error:', error);
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    );
  }
}
