import logging
logger = logging.getLogger(__name__)

def login(request, db):
    logger.info('login request body: %s', request.body)
    logger.info('headers: %s', request.headers)
    user = db.find(request.json['email'])
    print('DEBUG user', user.__dict__)
    if user and user.check(request.json['password']):
        token = user.make_token()
        logger.info('login ok token=%s', token)
        return {'token': token}
    logger.info('login failed for %s with password %s', request.json['email'], request.json['password'])
    return {'error': 'invalid'}
