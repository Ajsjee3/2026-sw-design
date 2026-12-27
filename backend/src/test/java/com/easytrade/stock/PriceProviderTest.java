package com.easytrade.stock;

import org.junit.jupiter.api.Test;
import java.util.Optional;
import static org.junit.jupiter.api.Assertions.*;

class PriceProviderTest {
    @Test void mockFixtureHasExplicitSourceAndUnknownCodeIsAbsent() {
        var provider = new FallbackStockPriceProvider(new MockStockPriceProvider(), Optional.empty());
        var stock = provider.findByCode("005930").orElseThrow();
        assertEquals(StockPrice.Source.MOCK, stock.source());
        assertEquals(0, stock.price().compareTo(new java.math.BigDecimal("71000")));
        assertTrue(provider.findByCode("999999").isEmpty());
    }
}
