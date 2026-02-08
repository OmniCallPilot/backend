"""
Supabase Realtime Helper

Supabase Realtime is automatically enabled when you update records through the Supabase client.
The frontend needs to subscribe to table changes to receive real-time updates.

Example frontend subscription:
```javascript
import { createClient } from '@supabase/supabase-js'

const supabase = createClient(SUPABASE_URL, SUPABASE_KEY)

// Subscribe to call_instances table updates
supabase
  .channel('call_instances_changes')
  .on(
    'postgres_changes',
    {
      event: 'UPDATE',
      schema: 'public',
      table: 'call_instances',
      filter: `mission_id=eq.${missionId}`
    },
    (payload) => {
      console.log('Call instance updated:', payload.new)
      // Update UI with new data
    }
  )
  .subscribe()

// Subscribe to all changes for a mission
supabase
  .channel('mission_changes')
  .on(
    'postgres_changes',
    {
      event: '*',  // INSERT, UPDATE, DELETE
      schema: 'public',
      table: 'call_instances',
      filter: `mission_id=eq.${missionId}`
    },
    (payload) => {
      // Handle all changes
    }
  )
  .subscribe()
```

The backend doesn't need to do anything special - just updating records via Supabase client
automatically triggers Realtime notifications to subscribed clients.
"""
