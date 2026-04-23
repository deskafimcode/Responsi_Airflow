
CREATE TABLE wired_articles (
    id SERIAL PRIMARY KEY,
    title TEXT,
    url TEXT,
    description TEXT,
    author TEXT,
    scraped_at TIMESTAMP,
    source TEXT
);

select title,author from wired_articles

select author,count(author) from wired_articles
group by author 
order by COUNT(author) desc
limit 3

select title,description from wired_articles
where title like '%AI%' or title like '%Climate%' 
or title like '%Security%' or description like '%AI%' 
or description like '%Climate%' or description like '%Security%'