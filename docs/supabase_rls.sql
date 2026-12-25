-- Örnek erişim kuralları. Tablo ve sütun adları koddan alınmıştır;
-- kendi projenizde çalıştırmadan önce şemanızla karşılaştırın.

-- Hangi kullanıcı (hasta ya da hekim) hangi hastayı görebilir
create table if not exists public.kullanici_hasta (
    kullanici_id uuid    not null references auth.users (id) on delete cascade,
    hasta_id     integer not null,
    primary key (kullanici_id, hasta_id)
);

alter table public.kullanici_hasta   enable row level security;
alter table public.sensor_verileri   enable row level security;
alter table public.tansiyon_verileri enable row level security;

-- Bu tablolarda önceden tanımlı, herkese açık (using true) kurallar varsa silin:
--   select tablename, policyname, roles, cmd, qual from pg_policies where schemaname = 'public';

create policy "kendi eslesmesini okur" on public.kullanici_hasta
    for select to authenticated using (kullanici_id = auth.uid());

create policy "yetkili hastanin olcumlerini okur" on public.sensor_verileri
    for select to authenticated
    using (hasta_id in (select hasta_id from public.kullanici_hasta where kullanici_id = auth.uid()));

create policy "yetkili hastanin tansiyonunu okur" on public.tansiyon_verileri
    for select to authenticated
    using (hasta_id in (select hasta_id from public.kullanici_hasta where kullanici_id = auth.uid()));

create policy "yetkili hastaya tansiyon ekler" on public.tansiyon_verileri
    for insert to authenticated
    with check (hasta_id in (select hasta_id from public.kullanici_hasta where kullanici_id = auth.uid()));

-- Cihaz publishable key ile yalnızca ekleme yapar, okuyamaz.
-- Sınır: anahtarı bilen biri sahte ölçüm ekleyebilir. Üründe her cihaza ayrı kimlik verilmelidir.
create policy "cihaz olcum ekler" on public.sensor_verileri
    for insert to anon with check (true);

-- Paneldeki get_sensor_trend_1min fonksiyonu SECURITY INVOKER olmalıdır;
-- SECURITY DEFINER ise yukarıdaki kuralları atlar.
