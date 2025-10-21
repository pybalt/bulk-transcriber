"""
Control de rate limits para la API de Gemini Flash.
"""

import time
from datetime import datetime, date
from typing import List, Tuple
import logging

logger = logging.getLogger(__name__)


class RateLimiter:
    """Controla la tasa de requests a la API de Gemini."""
    
    def __init__(self, rpm: int = 15, tpm: int = 1_000_000, rpd: int = 1_500):
        self.rpm = rpm
        self.tpm = tpm
        self.rpd = rpd
        
        self.requests_timestamps: List[float] = []
        self.tokens_last_minute: List[Tuple[float, int]] = []
        self.daily_requests = 0
        self.last_request_time = 0.0
        self.current_date = date.today()
        
        self.min_seconds_between_requests = 60 / rpm + 0.5
        
        logger.info(f"RateLimiter inicializado: {rpm} RPM, {tpm:,} TPM, {rpd:,} RPD")
    
    def _clean_old_records(self):
        """Elimina registros de más de 60 segundos."""
        current_time = time.time()
        cutoff_time = current_time - 60
        
        self.requests_timestamps = [ts for ts in self.requests_timestamps if ts > cutoff_time]
        self.tokens_last_minute = [(ts, tok) for ts, tok in self.tokens_last_minute if ts > cutoff_time]
    
    def _check_date_reset(self):
        """Resetea contador diario si cambió el día."""
        today = date.today()
        if today != self.current_date:
            logger.info(f"Nuevo día detectado ({today}), reseteando contador diario")
            self.daily_requests = 0
            self.current_date = today
    
    def wait_if_needed(self):
        """Espera el tiempo necesario para respetar rate limits."""
        self._clean_old_records()
        self._check_date_reset()
        
        current_time = time.time()
        
        # Verificar RPM
        if len(self.requests_timestamps) >= self.rpm:
            oldest_request = self.requests_timestamps[0]
            wait_until = oldest_request + 60
            if current_time < wait_until:
                wait_time = wait_until - current_time
                logger.warning(f"Rate limit RPM alcanzado. Esperando {wait_time:.1f}s")
                time.sleep(wait_time)
                current_time = time.time()
        
        # Verificar TPM
        tokens_used = sum(tok for _, tok in self.tokens_last_minute)
        if tokens_used >= self.tpm * 0.9:
            if self.tokens_last_minute:
                oldest_token_time = self.tokens_last_minute[0][0]
                wait_until = oldest_token_time + 60
                if current_time < wait_until:
                    wait_time = wait_until - current_time
                    logger.warning(f"Rate limit TPM alcanzado. Esperando {wait_time:.1f}s")
                    time.sleep(wait_time)
                    current_time = time.time()
        
        # Verificar tiempo mínimo entre requests
        if self.last_request_time > 0:
            time_since_last = current_time - self.last_request_time
            if time_since_last < self.min_seconds_between_requests:
                wait_time = self.min_seconds_between_requests - time_since_last
                logger.debug(f"Esperando {wait_time:.1f}s entre requests")
                time.sleep(wait_time)
        
        self.last_request_time = time.time()
    
    def record_request(self, tokens_used: int):
        """Registra un request realizado."""
        current_time = time.time()
        self.requests_timestamps.append(current_time)
        self.tokens_last_minute.append((current_time, tokens_used))
        self.daily_requests += 1
        
        logger.debug(f"Request registrado: {tokens_used:,} tokens. Total hoy: {self.daily_requests}/{self.rpd}")
    
    def can_make_request(self) -> bool:
        """Verifica si se puede hacer otro request."""
        self._check_date_reset()
        
        if self.daily_requests >= self.rpd:
            logger.error(f"Límite diario alcanzado: {self.daily_requests}/{self.rpd}")
            return False
        
        return True
    
    def get_status(self) -> dict:
        """Obtiene el estado actual del rate limiter."""
        self._clean_old_records()
        self._check_date_reset()
        
        current_time = time.time()
        tokens_used = sum(tok for _, tok in self.tokens_last_minute)
        
        return {
            'requests_last_minute': len(self.requests_timestamps),
            'tokens_last_minute': tokens_used,
            'daily_requests': self.daily_requests,
            'can_make_request': self.can_make_request(),
            'time_since_last_request': current_time - self.last_request_time if self.last_request_time > 0 else 0,
            'rpm_limit': self.rpm,
            'tpm_limit': self.tpm,
            'rpd_limit': self.rpd
        }