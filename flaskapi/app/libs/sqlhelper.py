#!/usr/bin/env python3
#-*- coding:utf-8 -*-
# @Author : 王先海
# @Time : 2020/3/6 10:44
import psycopg2
import os
from flask import current_app, jsonify
from app.libs.error_code import DatabaseError, NotFound, Success
from typing import List, Tuple, Any
from dbutils.pooled_db import PooledDB

db_pool = None


def init_db_pool(app):
    """在应用上下文中初始化数据库连接池。"""
    global db_pool
    db_config = app.config['DATABASE_CONFIG']

    is_production = os.environ.get('FLASK_ENV') == 'production'

    pool_params = {
        'creator': psycopg2,
        'blocking': True,
        'host': db_config['host'],
        'port': db_config['port'],
        'user': db_config['user'],
        'password': db_config['password'],
        'database': db_config['database'],
        'connect_timeout': 10,
        'keepalives': 1,
        'keepalives_idle': 30,
        'keepalives_interval': 10,
        'keepalives_count': 5,
        'setsession': [
            "SET statement_timeout = '30s'",
            "SET idle_in_transaction_session_timeout = '30s'",
            "SET lock_timeout = '10s'",
            "SET client_encoding = 'UTF8'",
            "SET timezone = 'Asia/Shanghai'"
        ]
    }

    if is_production:
        prod_params = {
            'maxconnections': 16,
            'mincached': 5,
            'maxcached': 10,
            'maxshared': 0,
            'maxusage': 10000,
            'application_name': 'coursethink_api_prod',
            'setsession': pool_params['setsession'] + [
                "SET work_mem = '128MB'",
                "SET maintenance_work_mem = '256MB'",
                "SET temp_buffers = '64MB'",
                "SET effective_cache_size = '6GB'",
                "SET random_page_cost = 1.1",
                "SET default_statistics_target = 100",
                "SET synchronous_commit = off"
            ]
        }
        pool_params.update(prod_params)
    else:
        dev_params = {
            'maxconnections': 10,
            'mincached': 2,
            'maxcached': 5,
            'maxshared': 5,
            'maxusage': 5000,
            'application_name': 'coursethink_api_dev',
            'setsession': pool_params['setsession'] + [
                "SET work_mem = '64MB'",
                "SET maintenance_work_mem = '128MB'",
                "SET temp_buffers = '32MB'",
                "SET effective_cache_size = '2GB'",
            ]
        }
        pool_params.update(dev_params)

    db_pool = PooledDB(**pool_params)
    app.extensions['db_pool'] = db_pool


class SQLHelper(object):
    @staticmethod
    def get_pool():
        """获取当前应用的数据库连接池。"""
        pool = current_app.extensions.get('db_pool')
        if not pool:
            pool = db_pool
        return pool

    @staticmethod
    def open():
        pool = SQLHelper.get_pool()
        if pool is None:
            raise RuntimeError('Database pool is not initialized. Make sure to call init_db_pool.')
        conn = pool.connection()
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        return conn, cursor

    @staticmethod
    def close(conn, cursor):
        """安全关闭游标和连接，兼容部分初始化失败的情况。"""
        if cursor is not None:
            try:
                cursor.close()
            except Exception:
                pass
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass

    @staticmethod
    def commitclose(conn, cursor):
        """提交后关闭，失败时回滚并仍关闭资源。"""
        try:
            if conn is not None:
                conn.commit()
        except Exception:
            if conn is not None:
                try:
                    conn.rollback()
                except Exception:
                    pass
            raise
        finally:
            SQLHelper.close(conn, cursor)

    @staticmethod
    def _rollback(conn):
        if conn is not None:
            try:
                conn.rollback()
            except Exception:
                pass

    @staticmethod
    def _fail(operation, error):
        """记录完整内部错误，但只向调用方抛出统一的通用数据库异常。"""
        try:
            current_app.logger.error(
                f'[SQLHelper][{operation}]数据库操作失败: {str(error)}',
                exc_info=True,
            )
        except Exception:
            pass
        raise DatabaseError() from error

    @staticmethod
    def Fetchone(sql, *args):
        conn = cursor = None
        try:
            conn, cursor = SQLHelper.open()
            cursor.execute(sql, args)
            row = cursor.fetchone()
            if row is None:
                return NotFound()
            return jsonify(row)
        except Exception as exc:
            SQLHelper._rollback(conn)
            SQLHelper._fail('Fetchone', exc)
        finally:
            SQLHelper.close(conn, cursor)

    @staticmethod
    def Fetchonedict(sql, *args):
        conn = cursor = None
        try:
            conn, cursor = SQLHelper.open()
            cursor.execute(sql, args)
            return cursor.fetchone()
        except Exception as exc:
            SQLHelper._rollback(conn)
            SQLHelper._fail('Fetchonedict', exc)
        finally:
            SQLHelper.close(conn, cursor)

    @staticmethod
    def Fetchall(sql, *args):
        conn = cursor = None
        try:
            conn, cursor = SQLHelper.open()
            cursor.execute(sql, args)
            rows = cursor.fetchall()
            if rows is None:
                return NotFound()
            return jsonify(rows)
        except Exception as exc:
            SQLHelper._rollback(conn)
            SQLHelper._fail('Fetchall', exc)
        finally:
            SQLHelper.close(conn, cursor)

    @staticmethod
    def Fetchalldict(sql, *args):
        conn = cursor = None
        try:
            conn, cursor = SQLHelper.open()
            cursor.execute(sql, args)
            rows = cursor.fetchall()
            if rows is None:
                return NotFound()
            return rows
        except Exception as exc:
            SQLHelper._rollback(conn)
            SQLHelper._fail('Fetchalldict', exc)
        finally:
            SQLHelper.close(conn, cursor)

    @staticmethod
    def Execute(sql, *args):
        conn = cursor = None
        try:
            conn, cursor = SQLHelper.open()
            cursor.execute(sql, args)
            conn.commit()
            return Success()
        except Exception as exc:
            SQLHelper._rollback(conn)
            SQLHelper._fail('Execute', exc)
        finally:
            SQLHelper.close(conn, cursor)

    @staticmethod
    def Executegetid(sql, *args):
        conn = cursor = None
        try:
            conn, cursor = SQLHelper.open()
            cursor.execute(sql, args)
            row = cursor.fetchone()
            conn.commit()
            return row
        except Exception as exc:
            SQLHelper._rollback(conn)
            SQLHelper._fail('Executegetid', exc)
        finally:
            SQLHelper.close(conn, cursor)

    @staticmethod
    def Callproc(name, *args):
        conn = cursor = None
        try:
            conn, cursor = SQLHelper.open()
            cursor.callproc(name, args)
            row = cursor.fetchone()
            conn.commit()
            return row
        except Exception as exc:
            SQLHelper._rollback(conn)
            SQLHelper._fail('Callproc', exc)
        finally:
            SQLHelper.close(conn, cursor)

    @staticmethod
    def ExecuteTest(sql, *args):
        conn = cursor = None
        try:
            conn, cursor = SQLHelper.open()
            cursor.execute(sql, args)
            conn.commit()
            return Success()
        except Exception as exc:
            SQLHelper._rollback(conn)
            SQLHelper._fail('ExecuteTest', exc)
        finally:
            SQLHelper.close(conn, cursor)

    @staticmethod
    def FetchallTest(sql, *args):
        conn = cursor = None
        try:
            conn, cursor = SQLHelper.open()
            cursor.execute(sql, args)
            rows = cursor.fetchall()
            if rows is None:
                return NotFound()
            return jsonify(rows)
        except Exception as exc:
            SQLHelper._rollback(conn)
            SQLHelper._fail('FetchallTest', exc)
        finally:
            SQLHelper.close(conn, cursor)

    @staticmethod
    def execute_many(sql: str, args_list: List[Tuple]) -> Any:
        """批量执行 SQL，全部成功才提交。"""
        conn = cursor = None
        try:
            conn, cursor = SQLHelper.open()
            cursor.executemany(sql, args_list)
            conn.commit()
            return Success()
        except Exception as exc:
            SQLHelper._rollback(conn)
            SQLHelper._fail('execute_many', exc)
        finally:
            SQLHelper.close(conn, cursor)

    @staticmethod
    def execute_transaction(queries: List[Tuple[str, Tuple]]) -> Any:
        """在同一事务中执行多条 SQL，任一条失败则整体回滚。"""
        conn = cursor = None
        try:
            conn, cursor = SQLHelper.open()
            for sql, args in queries:
                cursor.execute(sql, args)
            conn.commit()
            return Success()
        except Exception as exc:
            SQLHelper._rollback(conn)
            SQLHelper._fail('execute_transaction', exc)
        finally:
            SQLHelper.close(conn, cursor)
