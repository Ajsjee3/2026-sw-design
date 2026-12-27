package com.easytrade.mobile

import org.junit.Assert.assertEquals
import org.junit.Test
import java.math.BigDecimal

class QuotePresentationTest {
    @Test fun sourceLabelsAreExplicit() {
        assertEquals("모의 시세", priceSourceLabel("MOCK"))
        assertEquals("KIS 조회 시세", priceSourceLabel("KIS"))
        assertEquals("시세 없음", priceSourceLabel("UNAVAILABLE"))
        assertEquals("출처 미확인", priceSourceLabel(null))
    }

    @Test fun unavailableOrZeroNeverAppearsAsTradablePrice() {
        val quote = StockResponse("005930", "삼성전자", BigDecimal.ZERO, BigDecimal.ZERO, "UNAVAILABLE")
        assertEquals("시세 없음", stockPriceText(quote))
        assertEquals("시세 없음", stockPriceText(quote.copy(price = BigDecimal("71000"))))
        assertEquals("시세 없음", stockPriceText(quote.copy(source = "MOCK")))
    }
}
