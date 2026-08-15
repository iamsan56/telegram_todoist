import boto3
from boto3.dynamodb.conditions import Key
import os
from datetime import date, datetime, timedelta

REGION = os.environ.get('AWS_REGION', 'eu-north-1')
dynamodb = boto3.resource('dynamodb', region_name=REGION)
TABLE_NAME = os.environ.get('DYNAMO_TABLE', 'ProductivityOS')

def get_table():
    return dynamodb.Table(TABLE_NAME)

# ─────────────────────────────────────────────
# USER META (counters + streak)
# ─────────────────────────────────────────────

def get_user_meta(chat_id):
    table = get_table()
    resp = table.get_item(Key={'chat_id': str(chat_id), 'sk': 'USER#meta'})
    item = resp.get('Item')
    if not item:
        item = {
            'chat_id': str(chat_id),
            'sk': 'USER#meta',
            'total_completed': 0,
            'current_streak': 0,
            'longest_streak': 0,
            'last_activity_date': None,
            'join_date': date.today().isoformat(),
            'task_counter': 0,
            'proj_counter': 0,
            'note_counter': 0,
            'mile_counter': 0,
        }
        table.put_item(Item=item)
    return item

def _next_id(chat_id, counter_field):
    """Atomically increment a counter and return the new value."""
    table = get_table()
    # Ensure the meta item exists first
    get_user_meta(chat_id)
    resp = table.update_item(
        Key={'chat_id': str(chat_id), 'sk': 'USER#meta'},
        UpdateExpression='SET #cf = if_not_exists(#cf, :zero) + :one',
        ExpressionAttributeNames={'#cf': counter_field},
        ExpressionAttributeValues={':zero': 0, ':one': 1},
        ReturnValues='UPDATED_NEW'
    )
    return int(resp['Attributes'][counter_field])

def _update_streak(chat_id):
    """Update streak and total_completed after a task is finished."""
    meta = get_user_meta(chat_id)
    today = date.today().isoformat()
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    last = meta.get('last_activity_date')

    current_streak = int(meta.get('current_streak', 0))
    longest_streak = int(meta.get('longest_streak', 0))

    if last == today:
        pass  # already counted today
    elif last == yesterday:
        current_streak += 1
    else:
        current_streak = 1  # streak broken

    longest_streak = max(longest_streak, current_streak)
    total_completed = int(meta.get('total_completed', 0)) + 1

    get_table().update_item(
        Key={'chat_id': str(chat_id), 'sk': 'USER#meta'},
        UpdateExpression='SET current_streak=:cs, longest_streak=:ls, total_completed=:tc, last_activity_date=:la',
        ExpressionAttributeValues={
            ':cs': current_streak, ':ls': longest_streak,
            ':tc': total_completed, ':la': today,
        }
    )

# ─────────────────────────────────────────────
# TASKS
# ─────────────────────────────────────────────

def add_task(chat_id, title, category='general', project_id=None, milestone_id=None, due_date=None):
    task_id = _next_id(chat_id, 'task_counter')
    item = {
        'chat_id': str(chat_id),
        'sk': f'TASK#{task_id}',
        'task_id': task_id,
        'title': title,
        'category': category,
        'status': 'pending',
        'progress': 0,
        'created_at': datetime.now().isoformat(),
    }
    if project_id is not None:
        item['project_id'] = int(project_id)
    if milestone_id is not None:
        item['milestone_id'] = int(milestone_id)
    if due_date:
        item['due_date'] = due_date
    get_table().put_item(Item=item)
    return task_id

def get_all_tasks(chat_id):
    resp = get_table().query(
        KeyConditionExpression=Key('chat_id').eq(str(chat_id)) & Key('sk').begins_with('TASK#')
    )
    items = resp.get('Items', [])
    # Sort by sort_order (default 0), then by presence of due_date, then due_date, then created_at
    items.sort(key=lambda x: (
        int(x.get('sort_order', 0)), 
        0 if x.get('due_date') else 1, 
        x.get('due_date', ''), 
        x.get('sk', '')
    ))
    return items

def get_tasks_by_category(chat_id, category):
    return [t for t in get_all_tasks(chat_id) if t.get('category') == category]

def get_tasks_due_today(chat_id):
    today = date.today().isoformat()
    return [t for t in get_all_tasks(chat_id)
            if t.get('due_date') == today and t.get('status') != 'completed']

def get_overdue_tasks(chat_id):
    today = date.today().isoformat()
    return [t for t in get_all_tasks(chat_id)
            if t.get('due_date') and t.get('due_date') < today and t.get('status') != 'completed']

def get_tasks_due_tomorrow(chat_id):
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    return [t for t in get_all_tasks(chat_id)
            if t.get('due_date') == tomorrow and t.get('status') != 'completed']

def get_project_tasks(chat_id, proj_id):
    return [t for t in get_all_tasks(chat_id)
            if str(t.get('project_id', '')) == str(proj_id)]

def complete_task(chat_id, task_id):
    try:
        get_table().update_item(
            Key={'chat_id': str(chat_id), 'sk': f'TASK#{task_id}'},
            UpdateExpression='SET #s=:s, progress=:p, completed_at=:c',
            ExpressionAttributeNames={'#s': 'status'},
            ExpressionAttributeValues={':s': 'completed', ':p': 100, ':c': datetime.now().isoformat()},
            ConditionExpression='attribute_exists(sk)'
        )
        _update_streak(chat_id)
        return True
    except Exception as e:
        print(f"complete_task error: {e}")
        return False

def set_task_progress(chat_id, task_id, progress):
    try:
        status = 'completed' if progress == 100 else ('in_progress' if progress > 0 else 'pending')
        expr = 'SET progress=:p, #s=:s'
        vals = {':p': progress, ':s': status}
        if progress == 100:
            expr += ', completed_at=:c'
            vals[':c'] = datetime.now().isoformat()
            _update_streak(chat_id)
        get_table().update_item(
            Key={'chat_id': str(chat_id), 'sk': f'TASK#{task_id}'},
            UpdateExpression=expr,
            ExpressionAttributeNames={'#s': 'status'},
            ExpressionAttributeValues=vals,
            ConditionExpression='attribute_exists(sk)'
        )
        return True
    except Exception as e:
        print(f"set_task_progress error: {e}")
        return False

def set_due_date(chat_id, task_id, due_date):
    try:
        get_table().update_item(
            Key={'chat_id': str(chat_id), 'sk': f'TASK#{task_id}'},
            UpdateExpression='SET due_date=:d',
            ExpressionAttributeValues={':d': due_date},
            ConditionExpression='attribute_exists(sk)'
        )
        return True
    except Exception as e:
        print(f"set_due_date error: {e}")
        return False

def set_reminder_flag(chat_id, task_id, flag_name):
    try:
        get_table().update_item(
            Key={'chat_id': str(chat_id), 'sk': f'TASK#{task_id}'},
            UpdateExpression=f'SET {flag_name}=:v',
            ExpressionAttributeValues={':v': True},
            ConditionExpression='attribute_exists(sk)'
        )
        return True
    except Exception as e:
        print(f"set_reminder_flag error: {e}")
        return False

def update_task(chat_id, task_id, title=None, due_date=None, project_id=None, category=None):
    try:
        expr_parts = []
        vals = {}
        if title is not None:
            expr_parts.append('title=:t')
            vals[':t'] = title
        if due_date is not None:
            expr_parts.append('due_date=:d')
            vals[':d'] = due_date if due_date else None
        if project_id is not None:
            expr_parts.append('project_id=:p')
            vals[':p'] = int(project_id) if project_id else None
        if category is not None:
            expr_parts.append('category=:c')
            vals[':c'] = category
            
        if not expr_parts:
            return True
            
        get_table().update_item(
            Key={'chat_id': str(chat_id), 'sk': f'TASK#{task_id}'},
            UpdateExpression='SET ' + ', '.join(expr_parts),
            ExpressionAttributeValues=vals,
            ConditionExpression='attribute_exists(sk)'
        )
        return True
    except Exception as e:
        print(f"update_task error: {e}")
        return False

def delete_task(chat_id, task_id):
    try:
        get_table().delete_item(Key={'chat_id': str(chat_id), 'sk': f'TASK#{task_id}'})
        return True
    except Exception as e:
        print(f"delete_task error: {e}")
        return False

def update_task_orders(chat_id, task_ids):
    """
    Given a list of task_ids in their new visual order,
    updates their sort_order attribute.
    """
    try:
        table = get_table()
        for idx, task_id in enumerate(task_ids):
            table.update_item(
                Key={'chat_id': str(chat_id), 'sk': f'TASK#{task_id}'},
                UpdateExpression='SET sort_order = :val',
                ExpressionAttributeValues={':val': idx},
                ConditionExpression='attribute_exists(sk)'
            )
        return True
    except Exception as e:
        print(f"update_task_orders error: {e}")
        return False

def reset_task_orders(chat_id):
    try:
        tasks = get_all_tasks(chat_id)
        table = get_table()
        for t in tasks:
            if 'sort_order' in t and int(t['sort_order']) != 0:
                table.update_item(
                    Key={'chat_id': str(chat_id), 'sk': t['sk']},
                    UpdateExpression='SET sort_order = :val',
                    ExpressionAttributeValues={':val': 0},
                    ConditionExpression='attribute_exists(sk)'
                )
        return True
    except Exception as e:
        print(f"reset_task_orders error: {e}")
        return False

# ─────────────────────────────────────────────
# PROJECTS (containers)
# ─────────────────────────────────────────────

def add_project(chat_id, title, category, due_date=None):
    proj_id = _next_id(chat_id, 'proj_counter')
    item = {
        'chat_id': str(chat_id),
        'sk': f'PROJ#{proj_id}',
        'proj_id': proj_id,
        'title': title,
        'category': category,
        'status': 'in_progress',
        'created_at': datetime.now().isoformat(),
    }
    if due_date:
        item['due_date'] = due_date
    get_table().put_item(Item=item)
    return proj_id

def get_all_projects(chat_id):
    resp = get_table().query(
        KeyConditionExpression=Key('chat_id').eq(str(chat_id)) & Key('sk').begins_with('PROJ#')
    )
    return resp.get('Items', [])

def get_project(chat_id, proj_id):
    resp = get_table().get_item(Key={'chat_id': str(chat_id), 'sk': f'PROJ#{proj_id}'})
    return resp.get('Item')

def get_projects_by_category(chat_id, category):
    return [p for p in get_all_projects(chat_id) if p.get('category') == category]

def calc_project_progress(chat_id, proj_id):
    tasks = get_project_tasks(chat_id, proj_id)
    if not tasks:
        return 0
    return round(sum(int(t.get('progress', 0)) for t in tasks) / len(tasks))

def delete_project(chat_id, proj_id):
    try:
        milestones = get_project_milestones(chat_id, proj_id)
        for m in milestones:
            get_table().delete_item(Key={'chat_id': str(chat_id), 'sk': m['sk']})
        tasks = get_project_tasks(chat_id, proj_id)
        for t in tasks:
            get_table().delete_item(Key={'chat_id': str(chat_id), 'sk': t['sk']})
        get_table().delete_item(Key={'chat_id': str(chat_id), 'sk': f'PROJ#{proj_id}'})
        return True
    except Exception as e:
        print(f"delete_project error: {e}")
        return False

# ─────────────────────────────────────────────
# MILESTONES
# ─────────────────────────────────────────────

def add_milestone(chat_id, proj_id, title):
    mile_id = _next_id(chat_id, 'mile_counter')
    item = {
        'chat_id': str(chat_id),
        'sk': f'MILE#{proj_id}#{mile_id}',
        'mile_id': mile_id,
        'proj_id': int(proj_id),
        'title': title,
        'status': 'pending',
        'created_at': datetime.now().isoformat(),
    }
    get_table().put_item(Item=item)
    return mile_id

def get_project_milestones(chat_id, proj_id):
    resp = get_table().query(
        KeyConditionExpression=Key('chat_id').eq(str(chat_id)) & Key('sk').begins_with(f'MILE#{proj_id}#')
    )
    return resp.get('Items', [])

def complete_milestone(chat_id, proj_id, mile_id):
    try:
        get_table().update_item(
            Key={'chat_id': str(chat_id), 'sk': f'MILE#{proj_id}#{mile_id}'},
            UpdateExpression='SET #s=:s, completed_at=:c',
            ExpressionAttributeNames={'#s': 'status'},
            ExpressionAttributeValues={':s': 'completed', ':c': datetime.now().isoformat()},
            ConditionExpression='attribute_exists(sk)'
        )
        return True
    except:
        return False

# ─────────────────────────────────────────────
# NOTES
# ─────────────────────────────────────────────

def add_note(chat_id, text):
    note_id = _next_id(chat_id, 'note_counter')
    get_table().put_item(Item={
        'chat_id': str(chat_id),
        'sk': f'NOTE#{note_id}',
        'note_id': note_id,
        'text': text,
        'created_at': datetime.now().isoformat(),
    })
    return note_id

def get_all_notes(chat_id):
    resp = get_table().query(
        KeyConditionExpression=Key('chat_id').eq(str(chat_id)) & Key('sk').begins_with('NOTE#')
    )
    items = resp.get('Items', [])
    items.sort(key=lambda x: x.get('created_at', ''), reverse=True)
    return items

def delete_note(chat_id, note_id):
    try:
        get_table().delete_item(Key={'chat_id': str(chat_id), 'sk': f'NOTE#{note_id}'})
        return True
    except:
        return False

def clear_all_data(chat_id):
    """Wipes all data for a specific chat_id."""
    table = get_table()
    chat_id = str(chat_id)
    response = table.query(
        KeyConditionExpression=Key('chat_id').eq(chat_id)
    )
    items = response.get('Items', [])
    with table.batch_writer() as batch:
        for item in items:
            batch.delete_item(
                Key={
                    'chat_id': item['chat_id'],
                    'sk': item['sk']
                }
            )
    return True

# ─────────────────────────────────────────────
# PROGRESS CALCULATIONS
# ─────────────────────────────────────────────

def calc_overall_progress(chat_id):
    all_tasks = get_all_tasks(chat_id)
    if not all_tasks:
        return 0, 0, 0
    completed = len([t for t in all_tasks if t.get('status') == 'completed'])
    progress = round(sum(int(t.get('progress', 0)) for t in all_tasks) / len(all_tasks))
    return progress, completed, len(all_tasks)

def calc_category_progress(chat_id, category):
    tasks = get_tasks_by_category(chat_id, category)
    if not tasks:
        return 0, 0, 0
    completed = len([t for t in tasks if t.get('status') == 'completed'])
    progress = round(sum(int(t.get('progress', 0)) for t in tasks) / len(tasks))
    return progress, completed, len(tasks)

def get_weekly_stats(chat_id):
    all_tasks = get_all_tasks(chat_id)
    today = date.today()
    days = []
    for i in range(6, -1, -1):
        day_date = (today - timedelta(days=i)).isoformat()
        completed_that_day = [t for t in all_tasks
                               if t.get('completed_at', '').startswith(day_date)]
        count = len(completed_that_day)
        days.append({'date': day_date, 'completed': count})
    return days

def get_stats(chat_id):
    meta = get_user_meta(chat_id)
    all_tasks = get_all_tasks(chat_id)
    completed = [t for t in all_tasks if t.get('status') == 'completed']
    pending = [t for t in all_tasks if t.get('status') != 'completed']
    today = date.today().isoformat()
    overdue = [t for t in pending if t.get('due_date') and t.get('due_date') < today]
    total = len(all_tasks)
    comp_count = len(completed)
    rate = round(comp_count / total * 100) if total > 0 else 0
    return {
        'total_completed': int(meta.get('total_completed', comp_count)),
        'pending': len(pending),
        'overdue': len(overdue),
        'completion_rate': rate,
        'current_streak': int(meta.get('current_streak', 0)),
        'longest_streak': int(meta.get('longest_streak', 0)),
        'join_date': meta.get('join_date', 'Unknown'),
    }

# ─────────────────────────────────────────────
# SEARCH
# ─────────────────────────────────────────────

def search_all(chat_id, query):
    q = query.lower()
    results = {'tasks': [], 'projects': [], 'notes': []}
    for t in get_all_tasks(chat_id):
        if q in t.get('title', '').lower():
            results['tasks'].append(t)
    for p in get_all_projects(chat_id):
        if q in p.get('title', '').lower():
            results['projects'].append(p)
    for n in get_all_notes(chat_id):
        if q in n.get('text', '').lower():
            results['notes'].append(n)
    return results

# ─────────────────────────────────────────────
# SESSION STATE (for interactive conversation flows)
# ─────────────────────────────────────────────

def set_session(chat_id, state, data=None):
    """Store the current conversation state for a user."""
    table = get_table()
    if state is None:
        try:
            table.delete_item(Key={'chat_id': str(chat_id), 'sk': 'SESSION#current'})
        except Exception:
            pass
        return
    item = {
        'chat_id': str(chat_id),
        'sk': 'SESSION#current',
        'state': state,
        'updated_at': datetime.now().isoformat(),
    }
    if data:
        item['session_data'] = data
    table.put_item(Item=item)

def get_session(chat_id):
    """Get the current conversation state for a user."""
    resp = get_table().get_item(Key={'chat_id': str(chat_id), 'sk': 'SESSION#current'})
    return resp.get('Item')

def clear_session(chat_id):
    """Clear conversation state (end of flow)."""
    set_session(chat_id, None)

