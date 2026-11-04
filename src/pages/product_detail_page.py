"""saucedemo.com 상품 상세(Product Detail) 페이지."""

from __future__ import annotations

from playwright.sync_api import Locator, Page

from src.pages.base_page import BasePage


class ProductDetailPage(BasePage):
    #: base_url 기준 상대 경로 — 상세는 쿼리스트링(?id=)이 붙지만 경로는 동일하다.
    path = "/inventory-item.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        # 상세 화면 로케이터 선언 (data-test 속성 기반)
        self.name = page.get_by_test_id("inventory-item-name")
        self.desc = page.get_by_test_id("inventory-item-desc")
        self.price = page.get_by_test_id("inventory-item-price")
        # 주의: 상세의 담기/제거 버튼은 목록과 달리 정적 셀렉터(add-to-cart / remove)다.
        self.add_button = page.get_by_test_id("add-to-cart")
        self.remove_button = page.get_by_test_id("remove")
        self.back_button = page.get_by_test_id("back-to-products")

    def ready_locator(self) -> Locator:
        # 상세 화면에만 있는 '목록으로 돌아가기' 버튼으로 준비 완료를 판단한다.
        # 상품명(inventory-item-name)은 목록 화면의 상품명 6개와 test id 가 같아서,
        # 클릭 직후 화면 전환 전에 검사하면 6개가 잡혀 strict mode 위반으로 즉시 실패했다
        # (CI 야간 런 플레이키의 원인). 상세 전용 요소는 전환이 끝날 때까지 자동 대기한다.
        return self.back_button

    def add_to_cart(self) -> ProductDetailPage:
        """상세 화면에서 장바구니에 담기."""
        print("[ProductDetailPage] 장바구니 담기")  # 디버깅용
        self.add_button.click()
        return self

    def back_to_products(self) -> None:
        """상품 목록으로 복귀."""
        print("[ProductDetailPage] 상품 목록으로 복귀")  # 디버깅용
        self.back_button.click()
