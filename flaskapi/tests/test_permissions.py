# -*- coding: utf-8 -*-
"""接口权限与数据范围回归测试。

说明：测试使用当前应用的数据库配置（由 .secrets/db_password 或环境变量提供），
优先复用数据库中已有的账号与素材；不会修改真实素材正文，涉及临时账号的用例会自动清理。
"""

import base64
import logging
import time
import unittest
import uuid

import psycopg2
import psycopg2.extras
from authlib.jose import jwt
from werkzeug.security import generate_password_hash

from app.config.setting import SECRET_KEY
import wsgi


class PermissionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        logging.disable(logging.CRITICAL)
        cls.app = wsgi.app
        cls.client = cls.app.test_client()
        cfg = cls.app.config['DATABASE_CONFIG']
        cls.conn = psycopg2.connect(
            host=cfg['host'], port=cfg['port'], user=cfg['user'],
            password=cfg['password'], database=cfg['database'],
        )
        cls.conn.autocommit = True
        cls.db = cls.conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

        cls.db.execute(
            "SELECT id, username, role, department, token_version "
            "FROM users WHERE role='Ideological' ORDER BY id LIMIT 1"
        )
        cls.ideo = cls.db.fetchone()
        cls.db.execute(
            "SELECT id, username, role, department, token_version "
            "FROM users WHERE role='Party' ORDER BY id LIMIT 1"
        )
        cls.party = cls.db.fetchone()
        cls.head = None
        cls.own_article = None
        cls.other_article = None
        cls.db.execute(
            "SELECT id, username, role, department, token_version "
            "FROM users WHERE role='Headman' ORDER BY id"
        )
        for head in cls.db.fetchall():
            cls.db.execute(
                "SELECT id, title, department FROM article WHERE department=%s LIMIT 1",
                (head['department'],),
            )
            own = cls.db.fetchone()
            if not own:
                continue
            cls.db.execute(
                "SELECT id, title, department FROM article WHERE department<>%s LIMIT 1",
                (head['department'],),
            )
            other = cls.db.fetchone()
            if other:
                cls.head, cls.own_article, cls.other_article = head, own, other
                break

    @classmethod
    def tearDownClass(cls):
        cls.db.close()
        cls.conn.close()
        logging.disable(logging.NOTSET)

    def _token(self, user, exp_delta=3600, tv=None):
        payload = {
            'uid': user['id'],
            'username': user['username'],
            'role': user['role'],
            'token_version': user['token_version'] if tv is None else tv,
            'exp': int(time.time()) + exp_delta,
        }
        return jwt.encode({'alg': 'HS256'}, payload, SECRET_KEY).decode()

    def _auth(self, user):
        token = self._token(user)
        return {'Authorization': 'Basic ' + base64.b64encode((token + ':').encode()).decode()}

    def _raw_auth(self, token):
        return {'Authorization': 'Basic ' + base64.b64encode((token + ':').encode()).decode()}

    def test_expired_token_rejected(self):
        response = self.client.get('/v1/user/getuserinfo', headers=self._raw_auth(self._token(self.ideo, -10)))
        self.assertEqual(response.status_code, 401)

    def test_wrong_token_version_rejected(self):
        token = self._token(self.ideo, tv=int(self.ideo['token_version'] or 0) + 99)
        response = self.client.get('/v1/user/getuserinfo', headers=self._raw_auth(token))
        self.assertEqual(response.status_code, 401)

    def test_log_endpoints_only_admin_or_ideological(self):
        for path in (
            '/v1/manage/getreviewrecords',
            '/v1/manage/getoperation_records',
            '/v1/manage/getsystemlog',
        ):
            with self.subTest(path=path, role='Ideological'):
                body = self.client.get(path, headers=self._auth(self.ideo)).get_json()
                self.assertEqual(body.get('code'), 200)
            if self.party:
                with self.subTest(path=path, role='Party'):
                    body = self.client.get(path, headers=self._auth(self.party)).get_json()
                    self.assertEqual(body.get('code'), 403)
            if self.head:
                with self.subTest(path=path, role='Headman'):
                    body = self.client.get(path, headers=self._auth(self.head)).get_json()
                    self.assertEqual(body.get('code'), 403)

    def test_headman_preview_only_own_department(self):
        if not self.head:
            self.skipTest('缺少可用于测试的系部账号或跨部门素材')
        own = self.client.post(
            '/v1/manage/getnewsbyid_audit',
            headers=self._auth(self.head),
            json={'id': self.own_article['id']},
        ).get_json()
        self.assertEqual(own.get('code'), 200)
        other = self.client.post(
            '/v1/manage/getnewsbyid_audit',
            headers=self._auth(self.head),
            json={'id': self.other_article['id']},
        ).get_json()
        self.assertEqual(other.get('code'), 403)

    def test_party_cannot_delete_article(self):
        if not self.party or not self.other_article:
            self.skipTest('缺少可用于测试的党办账号或素材')
        body = self.client.post(
            '/v1/manage/deletearticlebyid',
            headers=self._auth(self.party),
            json={'id': self.other_article['id']},
        ).get_json()
        self.assertEqual(body.get('code'), 403)

    def test_headman_cannot_delete_or_edit_other_department(self):
        if not self.head:
            self.skipTest('缺少可用于测试的系部账号或跨部门素材')
        body = self.client.post(
            '/v1/manage/deletearticlebyid',
            headers=self._auth(self.head),
            json={'id': self.other_article['id']},
        ).get_json()
        self.assertEqual(body.get('code'), 403)

        self.db.execute(
            "SELECT id, title, articlekey, applicablemajors, contentkey, video_url, "
            "contents, typeone, typetwo, typethree, author, source, department "
            "FROM article WHERE id=%s",
            (self.other_article['id'],),
        )
        article = self.db.fetchone()
        payload = {
            'id': article['id'],
            'title': 'SHOULD_NOT_BE_UPDATED_BY_OTHER_DEPARTMENT',
            'articlekey': list(article['articlekey'] or []),
            'applicablemajors': article['applicablemajors'] or '',
            'contentkey': article['contentkey'] or '',
            'video_url': article['video_url'] or '',
            'contents': article['contents'] or '',
            'typeone': article['typeone'] or '',
            'typetwo': article['typetwo'] or '',
            'typethree': article['typethree'] or '',
            'author': article['author'] or '',
            'source': article['source'] or '',
            'department': article['department'] or '',
        }
        body = self.client.post(
            '/v1/manage/updatearticlebyid',
            headers=self._auth(self.head),
            json=payload,
        ).get_json()
        self.assertEqual(body.get('code'), 403)
        self.db.execute('SELECT title FROM article WHERE id=%s', (article['id'],))
        self.assertEqual(self.db.fetchone()['title'], article['title'])

    def test_movie_write_endpoints_require_admin_or_ideological(self):
        anon = self.client.post('/v1/movie/addmovie', json={'title': 'x', 'filename': 'x.mp4'})
        self.assertEqual(anon.status_code, 401)
        for user in (self.party, self.head):
            if not user:
                continue
            body = self.client.post(
                '/v1/movie/addmovie',
                headers=self._auth(user),
                json={'title': 'x', 'filename': 'x.mp4'},
            ).get_json()
            self.assertEqual(body.get('code'), 403)

    def test_ideological_cannot_create_or_delete_admin(self):
        username = 'perm_test_admin_' + uuid.uuid4().hex[:8]
        try:
            response = self.client.post(
                '/v1/user/adduser',
                headers=self._auth(self.ideo),
                json={
                    'username': username,
                    'password': 'StrongPass123',
                    'realname': '权限测试',
                    'department': '韶关校区',
                    'role': 'Admin',
                },
            ).get_json()
            self.assertEqual(response.get('code'), 403)
            self.db.execute('SELECT 1 FROM users WHERE username=%s', (username,))
            self.assertIsNone(self.db.fetchone())

            self.db.execute(
                "INSERT INTO users (username,password,realname,department,role,token_version) "
                "VALUES (%s,%s,%s,%s,'Admin',0)",
                (username, generate_password_hash('StrongPass123'), '权限测试', '韶关校区'),
            )
            response = self.client.delete(
                '/v1/user/deluser',
                headers=self._auth(self.ideo),
                json={'username': username},
            ).get_json()
            self.assertEqual(response.get('code'), 403)
            self.db.execute('SELECT 1 FROM users WHERE username=%s', (username,))
            self.assertIsNotNone(self.db.fetchone())
        finally:
            self.db.execute('DELETE FROM users WHERE username=%s', (username,))


if __name__ == '__main__':
    unittest.main()
