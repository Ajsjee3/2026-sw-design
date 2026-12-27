package com.easytrade.mobile

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithText
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import java.math.BigDecimal

@RunWith(AndroidJUnit4::class)
class StockCardQaTest {
    @get:Rule val compose = createComposeRule()

    @Test fun mockQuoteIsLabeledToTheUser() {
        compose.setContent {
            EasyTradeTheme {
                StockCard(StockResponse("005930", "삼성전자", BigDecimal("71000"), BigDecimal("1.5"), "MOCK")) {}
            }
        }
        compose.onNodeWithText("삼성전자").assertIsDisplayed()
        compose.onNodeWithText("모의 시세").assertIsDisplayed()
    }

    @Test fun unavailableQuoteDoesNotDisplayZeroWonAsARealPrice() {
        compose.setContent {
            EasyTradeTheme {
                StockCard(StockResponse("373220", "LG에너지솔루션", BigDecimal.ZERO, BigDecimal.ZERO, "UNAVAILABLE")) {}
            }
        }
        compose.onNodeWithText("LG에너지솔루션").assertIsDisplayed()
        compose.onAllNodesWithText("시세 없음")[0].assertIsDisplayed()
    }
}
