"""Plan production routes using verified capabilities; no cloud mutation."""

ROUTES = {'hyperframes-first', 'capcut-first', 'hybrid'}


def plan(route, *, capcut_timeline_verified=False, capcut_upload_verified=False):
    """Return an honest handoff plan; capability flags require live evidence."""
    if route not in ROUTES:
        raise ValueError('Unknown production route')
    if route == 'hyperframes-first':
        return {'route': route, 'authority': 'hyperframes', 'status': 'available',
                'capcut_handoff': 'verified' if capcut_upload_verified else 'manual'}
    ready = capcut_timeline_verified and (route != 'hybrid' or capcut_upload_verified)
    return {'route': route, 'authority': 'capcut' if ready else None,
            'status': 'available' if ready else 'blocked-unverified',
            'capcut_handoff': 'verified' if capcut_upload_verified else 'manual'}


def asset_allowed(*, free_verified, licensed_platforms, platforms):
    """Deny unverified pricing or rights for any requested destination."""
    return bool(free_verified and licensed_platforms and platforms and
                all(platform in licensed_platforms for platform in platforms))


def music_candidates(official_items):
    """Normalize results already returned by the official MCP; no acquisition or rights inference."""
    result=[]
    for item in official_items:
        identifier=item.get('resource_id');uri=item.get('stdraft_uri')
        if not identifier or not isinstance(uri,str) or not uri.startswith('sid://'):
            continue
        result.append({'resource_id':str(identifier),'stdraft_uri':uri,'title':item.get('title'),
                       'author':item.get('author'),'duration_ms':item.get('duration_ms'),
                       'cost':'unknown','rights':'unknown','acquired':False})
    return result
