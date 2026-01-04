/**
 * ChatKit session initialization endpoint
 * Forwards authentication context to agent service
 */
import { NextRequest, NextResponse } from 'next/server';

export async function GET(request: NextRequest) {
  try {
    // Extract authorization header
    const authHeader = request.headers.get('authorization');

    if (!authHeader) {
      return NextResponse.json(
        { error: 'Unauthorized' },
        { status: 401 }
      );
    }

    // For MVP, return a simple client secret
    // In production, this would call agent service to create ChatKit session
    const clientSecret = `cs_${Date.now()}_${Math.random().toString(36).substring(7)}`;

    return NextResponse.json({ client_secret: clientSecret });
  } catch (error) {
    console.error('Chat init error:', error);
    return NextResponse.json(
      { error: 'Failed to initialize chat' },
      { status: 500 }
    );
  }
}
