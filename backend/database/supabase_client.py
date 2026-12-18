from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from loguru import logger
from postgrest import APIResponse
from pydantic import BaseModel
from supabase import Client, create_client

from config import settings


# ════════════════════════════════════════════════════════════════════
# Database Response Models
# ════════════════════════════════════════════════════════════════════

class DatabaseHealthResponse(
    BaseModel
):
    healthy: bool

    database: str

    timestamp: datetime

    latency_ms: Optional[
        float
    ] = None


# ════════════════════════════════════════════════════════════════════
# Supabase Database Client
# ════════════════════════════════════════════════════════════════════

class SupabaseClient:
    """
    Centralized database access layer
    for ARIA Health Companion.

    Responsibilities:
    - singleton DB management
    - reusable DB workflows
    - async-safe database access
    - structured query helpers
    - production-grade DB architecture
    """

    _instance: Optional[
        "SupabaseClient"
    ] = None

    _client: Optional[
        Client
    ] = None

    _lock = asyncio.Lock()

    # ════════════════════════════════════════════════════════════════
    # Singleton Initialization
    # ════════════════════════════════════════════════════════════════

    def __new__(
        cls,
    ) -> "SupabaseClient":

        if cls._instance is None:

            cls._instance = super(
                SupabaseClient,
                cls,
            ).__new__(cls)

        return cls._instance

    def __init__(
        self,
    ) -> None:

        if self._client is None:

            self._initialize_client()

    # ════════════════════════════════════════════════════════════════
    # Client Initialization
    # ════════════════════════════════════════════════════════════════

    def _initialize_client(
        self,
    ) -> None:
        """
        Secure Supabase initialization.
        """

        try:

            self._client = (
                create_client(
                    settings.SUPABASE_URL,
                    settings
                    .SUPABASE_SERVICE_KEY,
                )
            )

            logger.success(
                """
                Supabase client initialized
                successfully
                """
            )

        except Exception as e:

            logger.critical(
                f"""
                Failed to initialize
                Supabase client
                error={str(e)}
                """
            )

            raise RuntimeError(
                "Database initialization failed"
            )

    # ════════════════════════════════════════════════════════════════
    # Public Client Accessor
    # ════════════════════════════════════════════════════════════════

    @property
    def client(
        self,
    ) -> Client:
        """
        Retrieve reusable DB client.
        """

        if self._client is None:

            self._initialize_client()

        return self._client

    # ════════════════════════════════════════════════════════════════
    # Database Health Check
    # ════════════════════════════════════════════════════════════════

    async def health_check(
        self,
    ) -> Dict[str, Any]:
        """
        Validate database connectivity.
        """

        start = (
            datetime.now(
                timezone.utc
            )
        )

        try:

            await asyncio.to_thread(
                lambda:
                self.client.table(
                    "users"
                )
                .select("id")
                .limit(1)
                .execute()
            )

            latency = (
                (
                    datetime.now(
                        timezone.utc
                    )
                    - start
                ).total_seconds()
                * 1000
            )

            response = (
                DatabaseHealthResponse(
                    healthy=True,
                    database="supabase",
                    timestamp=(
                        datetime.now(
                            timezone.utc
                        )
                    ),
                    latency_ms=latency,
                )
            )

            logger.info(
                """
                Database health check passed
                """
            )

            return (
                response.model_dump()
            )

        except Exception as e:

            logger.error(
                f"""
                Database health check failed
                error={str(e)}
                """
            )

            return (
                DatabaseHealthResponse(
                    healthy=False,
                    database="supabase",
                    timestamp=(
                        datetime.now(
                            timezone.utc
                        )
                    ),
                ).model_dump()
            )

    # ════════════════════════════════════════════════════════════════
    # Generic SELECT Query
    # ════════════════════════════════════════════════════════════════

    async def fetch_one(
        self,
        table: str,
        filters: Dict[str, Any],
    ) -> Optional[
        Dict[str, Any]
    ]:
        """
        Fetch single database record.
        """

        try:

            query = (
                self.client.table(
                    table
                ).select("*")
            )

            for (
                key,
                value,
            ) in filters.items():

                query = query.eq(
                    key,
                    value,
                )

            result = (
                await asyncio.to_thread(
                    query.limit(
                        1
                    ).execute
                )
            )

            if not result.data:
                return None

            return result.data[0]

        except Exception as e:

            logger.error(
                f"""
                fetch_one failed
                table={table}
                error={str(e)}
                """
            )

            raise RuntimeError(
                "Database query failed"
            )

    # ════════════════════════════════════════════════════════════════
    # Generic SELECT MANY
    # ════════════════════════════════════════════════════════════════

    async def fetch_many(
        self,
        table: str,
        filters: Optional[
            Dict[str, Any]
        ] = None,
        limit: int = 100,
    ) -> List[
        Dict[str, Any]
    ]:
        """
        Fetch multiple records.
        """

        try:

            query = (
                self.client.table(
                    table
                ).select("*")
            )

            if filters:

                for (
                    key,
                    value,
                ) in filters.items():

                    query = query.eq(
                        key,
                        value,
                    )

            result = (
                await asyncio.to_thread(
                    query.limit(
                        limit
                    ).execute
                )
            )

            return result.data or []

        except Exception as e:

         logger.exception(
        f"""
        fetch_many failed
        table={table}
        filters={filters}
        error={repr(e)}
        """
    )

         raise e

    # ════════════════════════════════════════════════════════════════
    # Insert Record
    # ════════════════════════════════════════════════════════════════

    async def insert(
        self,
        table: str,
        payload: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Insert database record.
        """

        try:

            result = (
                await asyncio.to_thread(
                    lambda:
                    self.client.table(
                        table
                    )
                    .insert(payload)
                    .execute()
                )
            )

            logger.info(
                f"""
                Insert successful
                table={table}
                """
            )

            return result.data[0]

        except Exception as e:

            logger.error(
                f"""
                Insert failed
                table={table}
                error={str(e)}
                """
            )

            raise RuntimeError(
                "Database insert failed"
            )

    # ════════════════════════════════════════════════════════════════
    # Update Record
    # ════════════════════════════════════════════════════════════════

    async def update(
        self,
        table: str,
        filters: Dict[str, Any],
        payload: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Update database record.
        """

        try:

            query = (
                self.client.table(
                    table
                ).update(payload)
            )

            for (
                key,
                value,
            ) in filters.items():

                query = query.eq(
                    key,
                    value,
                )

            result = (
                await asyncio.to_thread(
                    query.execute
                )
            )

            logger.info(
                f"""
                Update successful
                table={table}
                """
            )

            return result.data[0]

        except Exception as e:

            logger.error(
                f"""
                Update failed
                table={table}
                error={str(e)}
                """
            )

            raise RuntimeError(
                "Database update failed"
            )

    # ════════════════════════════════════════════════════════════════
    # Delete Record
    # ════════════════════════════════════════════════════════════════

    async def delete(
        self,
        table: str,
        filters: Dict[str, Any],
    ) -> bool:
        """
        Delete database record.
        """

        try:

            query = (
                self.client.table(
                    table
                ).delete()
            )

            for (
                key,
                value,
            ) in filters.items():

                query = query.eq(
                    key,
                    value,
                )

            await asyncio.to_thread(
                query.execute
            )

            logger.warning(
                f"""
                Delete successful
                table={table}
                """
            )

            return True

        except Exception as e:

            logger.error(
                f"""
                Delete failed
                table={table}
                error={str(e)}
                """
            )

            raise RuntimeError(
                "Database delete failed"
            )

    # ════════════════════════════════════════════════════════════════
    # Vector Search Readiness
    # ════════════════════════════════════════════════════════════════

    async def execute_rpc(
        self,
        function_name: str,
        params: Dict[str, Any],
    ) -> Any:
        """
        Execute pgvector RPC functions.
        """

        try:

            result = (
                await asyncio.to_thread(
                    lambda:
                    self.client.rpc(
                        function_name,
                        params,
                    ).execute()
                )
            )

            return result.data

        except Exception as e:

            logger.error(
                f"""
                RPC execution failed
                function={function_name}
                error={str(e)}
                """
            )

            raise RuntimeError(
                "Database RPC failed"
            )

    # ════════════════════════════════════════════════════════════════
    # Batch Insert Support
    # ════════════════════════════════════════════════════════════════

    async def batch_insert(
        self,
        table: str,
        payloads: List[
            Dict[str, Any]
        ],
    ) -> List[
        Dict[str, Any]
    ]:
        """
        Bulk insert optimized workflow.
        """

        try:

            result = (
                await asyncio.to_thread(
                    lambda:
                    self.client.table(
                        table
                    )
                    .insert(
                        payloads
                    )
                    .execute()
                )
            )

            logger.info(
                f"""
                Batch insert completed
                table={table}
                records={len(payloads)}
                """
            )

            return result.data

        except Exception as e:

            logger.error(
                f"""
                Batch insert failed
                table={table}
                error={str(e)}
                """
            )

            raise RuntimeError(
                "Batch insert failed"
            )

    # ════════════════════════════════════════════════════════════════
    # Realtime Readiness
    # ════════════════════════════════════════════════════════════════

    async def realtime_ready(
        self,
    ) -> bool:
        """
        Realtime expansion readiness.
        """

        return True


# ════════════════════════════════════════════════════════════════════
# Singleton Database Instance
# ════════════════════════════════════════════════════════════════════

supabase_db = SupabaseClient()