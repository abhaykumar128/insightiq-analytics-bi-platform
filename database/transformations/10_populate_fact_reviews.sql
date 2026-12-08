-- ==============================================================================
-- Transformation: 10_populate_fact_reviews.sql
-- Description: Transforms customer reviews into fact_reviews with sentiment metrics
-- Target: warehouse.fact_reviews
-- Grain: One row per customer feedback submission (review_id, order_id)
-- Idempotent: ON CONFLICT (review_id, order_id) DO UPDATE
-- ==============================================================================

INSERT INTO warehouse.fact_reviews (
    review_id,
    order_id,
    order_fact_key,
    customer_key,
    review_creation_date_key,
    review_answer_date_key,
    review_score,
    review_response_time_hours,
    has_comment_title,
    has_comment_message,
    review_comment_title,
    review_comment_message,
    review_creation_date,
    review_answer_timestamp,
    created_at,
    updated_at
)
SELECT 
    sr.review_id,
    sr.order_id,
    fo.order_fact_key,
    fo.customer_key,
    TO_CHAR(sr.review_creation_date, 'YYYYMMDD')::INT AS review_creation_date_key,
    TO_CHAR(sr.review_answer_timestamp, 'YYYYMMDD')::INT AS review_answer_date_key,
    sr.review_score,
    ROUND(EXTRACT(EPOCH FROM (sr.review_answer_timestamp - sr.review_creation_date)) / 3600.0, 2) AS review_response_time_hours,
    CASE WHEN sr.review_comment_title IS NOT NULL AND TRIM(sr.review_comment_title) != '' THEN TRUE ELSE FALSE END AS has_comment_title,
    CASE WHEN sr.review_comment_message IS NOT NULL AND TRIM(sr.review_comment_message) != '' THEN TRUE ELSE FALSE END AS has_comment_message,
    sr.review_comment_title,
    sr.review_comment_message,
    sr.review_creation_date,
    sr.review_answer_timestamp,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
FROM staging.stg_reviews sr
JOIN warehouse.fact_orders fo ON sr.order_id = fo.order_id
ON CONFLICT (review_id, order_id) DO UPDATE SET
    review_score = EXCLUDED.review_score,
    review_response_time_hours = EXCLUDED.review_response_time_hours,
    has_comment_title = EXCLUDED.has_comment_title,
    has_comment_message = EXCLUDED.has_comment_message,
    review_comment_title = EXCLUDED.review_comment_title,
    review_comment_message = EXCLUDED.review_comment_message,
    updated_at = CURRENT_TIMESTAMP;
