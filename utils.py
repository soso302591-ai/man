import re
import random
import string
from datetime import datetime, timedelta

def validate_phone(phone):
    """Validate Egyptian phone number (11 digits)"""
    return re.match(r'^01[0-9]{9}$', phone) is not None

def generate_captcha():
    """Generate simple captcha"""
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))

def generate_payment_phone():
    """Generate a random payment phone number"""
    # Generate a single random phone number
    prefixes = ['01274', '01085', '01122', '01095', '01012']
    prefix = random.choice(prefixes)
    suffix = random.randint(100000, 999999)
    return f"{prefix}{suffix}"

def calculate_daily_income(orders):
    """Calculate total daily income from active orders"""
    total = 0
    for order in orders:
        if order['status'] == 'active':
            total += order['daily_income']
    return total

def update_order_progress(orders):
    """Update order progress and status"""
    updated_orders = []

    for order in orders:
        if order['status'] == 'countdown':
            countdown_end = datetime.fromisoformat(order['countdown_end'])
            if datetime.now() >= countdown_end:
                order['status'] = 'ready'

        updated_orders.append(order)

    return updated_orders

def calculate_team_commission(user, users):
    """Calculate team statistics and commissions"""
    team_stats = {
        'direct_members': 0,
        'total_members': 0,
        'total_deposits': 0,
        'total_commissions': 0,
        'level1': [],
        'level2': [],
        'level3': [],
        'members': []
    }

    # Get level 1 team members (direct invites)
    for member_info in user.get('team_members', []):
        member_phone = member_info['phone']
        if member_phone in users:
            member = users[member_phone]
            team_stats['direct_members'] += 1
            team_stats['total_members'] += 1
            member_deposits = member.get('total_investment', 0)
            team_stats['total_deposits'] += member_deposits

            level1_member = {
                'phone': hide_phone_digits(member_phone),
                'vip_level': member.get('vip_level', 0),
                'total_investment': member_deposits,
                'joined_at': member_info.get('joined_at', ''),
                'deposits': member_deposits
            }
            team_stats['level1'].append(level1_member)
            team_stats['members'].append(level1_member)

            # Get level 2 members (members invited by level 1)
            for level2_info in member.get('team_members', []):
                level2_phone = level2_info['phone']
                if level2_phone in users:
                    level2_member = users[level2_phone]
                    team_stats['total_members'] += 1
                    level2_deposits = level2_member.get('total_investment', 0)
                    team_stats['total_deposits'] += level2_deposits

                    level2_data = {
                        'phone': hide_phone_digits(level2_phone),
                        'vip_level': level2_member.get('vip_level', 0),
                        'total_investment': level2_deposits,
                        'joined_at': level2_info.get('joined_at', ''),
                        'deposits': level2_deposits,
                        'referred_by': hide_phone_digits(member_phone)
                    }
                    team_stats['level2'].append(level2_data)

                    # Get level 3 members (members invited by level 2)
                    for level3_info in level2_member.get('team_members', []):
                        level3_phone = level3_info['phone']
                        if level3_phone in users:
                            level3_member = users[level3_phone]
                            team_stats['total_members'] += 1
                            level3_deposits = level3_member.get('total_investment', 0)
                            team_stats['total_deposits'] += level3_deposits

                            level3_data = {
                                'phone': hide_phone_digits(level3_phone),
                                'vip_level': level3_member.get('vip_level', 0),
                                'total_investment': level3_deposits,
                                'joined_at': level3_info.get('joined_at', ''),
                                'deposits': level3_deposits,
                                'referred_by': hide_phone_digits(level2_phone)
                            }
                            team_stats['level3'].append(level3_data)

    return team_stats

def hide_phone_digits(phone):
    """Hide middle digits of phone number for privacy"""
    if len(phone) >= 8:
        return phone[:3] + "****" + phone[-4:]
    return phone